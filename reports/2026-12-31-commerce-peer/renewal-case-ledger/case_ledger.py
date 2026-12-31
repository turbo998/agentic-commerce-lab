"""Single-tenant synthetic case/command ledger; no identity or provider client.

Trusted fixture methods stand in for verified identity, approvals and native
evidence. Local SQL atomicity does not include any external business effect.
"""

import json
import sqlite3
import time
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import Path
from typing import Literal
from uuid import uuid4


class Operation(StrEnum):
    """Illustrative commercial operations, not real provider endpoints."""

    REPAIR = "repair_projection"
    OFFER = "send_retention_offer"
    CHARGE = "charge_renewal"


class CommandState(StrEnum):
    """Local dispatch observations, never a financial settlement status."""

    QUEUED = "queued"
    DISPATCHING = "dispatching"
    UNKNOWN = "outcome_unknown"
    CONFIRMED = "fixture_confirmed"
    REJECTED = "fixture_rejected_final"
    SUPERSEDED = "superseded_before_dispatch"


class LedgerRuleError(ValueError):
    """An explicit local policy/identity-binding conflict."""

    def __init__(self, code: str, detail: str) -> None:
        self.code = code
        super().__init__(f"{code}: {detail}")


def _identifier(value: str) -> None:
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 200:
        raise LedgerRuleError("INVALID_REFERENCE", "Use a canonical nonempty fixture reference.")


def _integer(value: int, *, positive: bool = False) -> None:
    if type(value) is not int or not (1 if positive else 0) <= value <= 2**63 - 1:
        raise LedgerRuleError("INVALID_INTEGER", "Use a nonnegative signed-64-bit integer.")


def _epoch() -> int:
    return int(time.time())


@dataclass(frozen=True)
class Evidence:
    """Trusted synthetic readback, not facts extracted from a model response."""

    billing: Literal["paid", "unpaid", "unknown"] = "unknown"
    grant_active: bool | None = None
    projection_missing: bool | None = None
    runtime_allowed: bool | None = None
    marketing_allowed: bool | None = None
    grant_ref: str | None = None
    draft_ref: str | None = None
    invoice_ref: str | None = None
    amount_minor: int | None = None
    currency: str | None = None

    def __post_init__(self) -> None:
        if self.billing not in {"paid", "unpaid", "unknown"}:
            raise LedgerRuleError("INVALID_EVIDENCE", "Unknown billing evidence value.")
        for flag in (self.grant_active, self.projection_missing, self.runtime_allowed, self.marketing_allowed):
            if flag is not None and type(flag) is not bool:
                raise LedgerRuleError("INVALID_EVIDENCE", "Evidence flags must preserve bool or None.")
        for reference in (self.grant_ref, self.draft_ref, self.invoice_ref):
            if reference is not None:
                _identifier(reference)
        if self.amount_minor is not None:
            _integer(self.amount_minor)
        if self.currency is not None and (
            not isinstance(self.currency, str) or len(self.currency) != 3
            or not self.currency.isascii() or not self.currency.isupper() or not self.currency.isalpha()
        ):
            raise LedgerRuleError("INVALID_EVIDENCE", "Currency must be an explicit three-letter code.")


@dataclass(frozen=True)
class Request:
    """Frozen retry identity; actor is a fixture label, not authentication."""

    case_id: str
    key: str
    revision: int
    actor: Literal["automation", "human"]
    operation: Operation
    approval_id: str

    def __post_init__(self) -> None:
        for reference in (self.case_id, self.key, self.approval_id):
            _identifier(reference)
        _integer(self.revision, positive=True)
        if self.actor not in {"automation", "human"} or not isinstance(self.operation, Operation):
            raise LedgerRuleError("INVALID_REQUEST", "Use a supported fixture actor and operation.")


@dataclass(frozen=True)
class Case:
    """Current local case snapshot with an independently retained active intent."""

    case_id: str
    revision: int
    owner: str
    evidence: Evidence
    active_command: str | None


@dataclass(frozen=True)
class Command:
    """Persisted local command/outbox row, not proof of an external effect."""

    command_id: str
    request: Request
    accepted_revision: int
    target_ref: str
    payload: dict[str, str | int]
    state: CommandState
    reason: str | None
    provider_ref: str | None


@dataclass(frozen=True)
class DispatchDecision:
    """Only allow_dispatch permits the fictional caller to start its fake work."""

    allow_dispatch: bool
    command: Command
    reason: str


class CaseLedger:
    """Local serialized authority/outbox experiment, not production authorization.

    One case represents one renewal incident. Authentication, multi-tenancy,
    provider verification, external deduplication and worker fencing are outside
    this lab. Do not expose trusted fixture methods as customer-facing APIs.
    """

    def __init__(self, path: Path, *, clock: Callable[[], int] = _epoch) -> None:
        self.path = Path(path)
        self.clock = clock
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS cases (
                    case_id TEXT PRIMARY KEY, revision INTEGER NOT NULL,
                    owner TEXT NOT NULL, evidence TEXT NOT NULL, active_command TEXT
                );
                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases,
                    revision INTEGER NOT NULL, actor TEXT NOT NULL, operation TEXT NOT NULL,
                    expires_at INTEGER NOT NULL, used_by TEXT
                );
                CREATE TABLE IF NOT EXISTS commands (
                    command_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases,
                    request_key TEXT NOT NULL, request TEXT NOT NULL,
                    accepted_revision INTEGER NOT NULL, operation TEXT NOT NULL,
                    target_ref TEXT NOT NULL, payload TEXT NOT NULL,
                    state TEXT NOT NULL, reason TEXT, provider_ref TEXT,
                    UNIQUE(case_id, request_key)
                );
                CREATE UNIQUE INDEX IF NOT EXISTS one_live_or_confirmed_target
                    ON commands(case_id, operation, target_ref)
                    WHERE state NOT IN ('superseded_before_dispatch', 'fixture_rejected_final');
            """)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA synchronous=FULL")
        return db

    @contextmanager
    def _write(self) -> Iterator[sqlite3.Connection]:
        with closing(self._connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    @staticmethod
    def _case(db: sqlite3.Connection, case_id: str) -> Case:
        row = db.execute("SELECT * FROM cases WHERE case_id=?", (case_id,)).fetchone()
        if row is None:
            raise LedgerRuleError("CASE_NOT_FOUND", "Read the original case; do not create an implicit replacement.")
        return Case(row["case_id"], row["revision"], row["owner"],
                    Evidence(**json.loads(row["evidence"])), row["active_command"])

    @staticmethod
    def _command(row: sqlite3.Row) -> Command:
        request = json.loads(row["request"])
        request["operation"] = Operation(request["operation"])
        return Command(row["command_id"], Request(**request), row["accepted_revision"],
                       row["target_ref"], json.loads(row["payload"]), CommandState(row["state"]),
                       row["reason"], row["provider_ref"])

    @classmethod
    def _read_command(cls, db: sqlite3.Connection, command_id: str) -> Command:
        row = db.execute("SELECT * FROM commands WHERE command_id=?", (command_id,)).fetchone()
        if row is None:
            raise LedgerRuleError("COMMAND_NOT_FOUND", "Recover by the original persisted command identity.")
        return cls._command(row)

    @staticmethod
    def _approval_matches(row: sqlite3.Row | None, request: Request) -> bool:
        expected = (request.case_id, request.revision, request.actor, request.operation.value)
        return row is not None and tuple(row[name] for name in
            ("case_id", "revision", "actor", "operation")) == expected

    @staticmethod
    def _payload(evidence: Evidence, operation: Operation) -> tuple[str, dict[str, str | int]]:
        if operation is Operation.REPAIR:
            flags = (evidence.grant_active, evidence.projection_missing, evidence.runtime_allowed)
            if any(flag is None for flag in flags) or evidence.grant_ref is None:
                raise LedgerRuleError("EVIDENCE_REQUIRED", "Repair requires current grant/projection/runtime facts.")
            if not all(flags):
                raise LedgerRuleError("REPAIR_NOT_ALLOWED", "Current evidence does not justify projection repair.")
            return evidence.grant_ref, {"grant_ref": evidence.grant_ref, "projection": "active"}
        if operation is Operation.OFFER:
            if evidence.marketing_allowed is None:
                raise LedgerRuleError("EVIDENCE_REQUIRED", "Retention messaging requires current purpose/channel evidence.")
            if not evidence.marketing_allowed:
                raise LedgerRuleError("CONSENT_DENIED", "Capacity or a support request does not override suppression.")
            if evidence.draft_ref is None:
                raise LedgerRuleError("EVIDENCE_REQUIRED", "Retention messaging requires an exact approved draft reference.")
            return evidence.draft_ref, {"draft_ref": evidence.draft_ref}
        if evidence.billing == "paid":
            raise LedgerRuleError("ALREADY_PAID", "A feature-recovery incident cannot recharge a paid renewal.")
        if evidence.billing != "unpaid" or not evidence.invoice_ref or (
            evidence.amount_minor is None or evidence.amount_minor <= 0 or evidence.currency is None
        ):
            raise LedgerRuleError("EVIDENCE_REQUIRED", "A charge needs explicit unpaid invoice, positive amount and currency.")
        return evidence.invoice_ref, {"invoice_ref": evidence.invoice_ref,
                                      "amount_minor": evidence.amount_minor, "currency": evidence.currency}

    def create_fixture_case(self, case_id: str, evidence: Evidence, *, owner: str = "automation") -> None:
        """Insert a trusted synthetic case; no provider data is fetched."""
        _identifier(case_id)
        if not isinstance(evidence, Evidence) or owner not in {"automation", "human"}:
            raise LedgerRuleError("INVALID_CASE", "Use validated fixture evidence and owner.")
        with self._write() as db:
            db.execute("INSERT INTO cases VALUES (?,1,?,?,NULL)",
                       (case_id, owner, json.dumps(asdict(evidence), sort_keys=True)))

    def read_case(self, case_id: str) -> Case:
        """Read without a writer transaction or authority mutation."""
        with closing(self._connect()) as db:
            return self._case(db, case_id)

    def commands(self, case_id: str) -> list[Command]:
        """Read local outbox rows, never evidence of real provider effects."""
        with closing(self._connect()) as db:
            return [self._command(row) for row in db.execute(
                "SELECT * FROM commands WHERE case_id=? ORDER BY command_id", (case_id,))]

    def approve_fixture(self, approval_id: str, request: Request, *, expires_at: int) -> None:
        """Record trusted fixture approval; this method authenticates nobody."""
        _identifier(approval_id)
        _integer(expires_at, positive=True)
        if approval_id != request.approval_id:
            raise LedgerRuleError("APPROVAL_BINDING", "Approval identity must match the frozen request.")
        with self._write() as db:
            case = self._case(db, request.case_id)
            now = self.clock()
            _integer(now)
            if case.revision != request.revision or expires_at <= now:
                raise LedgerRuleError("STALE_APPROVAL", "Approve the current case with a future fixture deadline.")
            db.execute("INSERT INTO approvals VALUES (?,?,?,?,?,?,NULL)",
                       (approval_id, request.case_id, request.revision, request.actor,
                        request.operation.value, expires_at))

    def revise_fixture(self, case_id: str, *, expected_revision: int,
                       owner: str, evidence: Evidence) -> Case:
        """Advance trusted evidence/ownership while retaining any unresolved intent."""
        if owner not in {"automation", "human"} or not isinstance(evidence, Evidence):
            raise LedgerRuleError("INVALID_CASE", "Use validated fixture evidence and owner.")
        with self._write() as db:
            case = self._case(db, case_id)
            if case.revision != expected_revision:
                raise LedgerRuleError("STALE_CASE", "Re-read before revising this case.")
            db.execute("UPDATE cases SET revision=revision+1, owner=?, evidence=? WHERE case_id=?",
                       (owner, json.dumps(asdict(evidence), sort_keys=True), case_id))
            return self._case(db, case_id)

    def submit(self, request: Request) -> Command:
        """Atomically consume approval, reserve this case and insert its outbox row."""
        encoded = json.dumps(asdict(request), sort_keys=True)
        with self._write() as db:
            previous = db.execute("SELECT * FROM commands WHERE case_id=? AND request_key=?",
                                  (request.case_id, request.key)).fetchone()
            if previous is not None:
                if previous["request"] != encoded:
                    raise LedgerRuleError("IDEMPOTENCY_CONFLICT", "The key belongs to a different frozen request.")
                return self._command(previous)
            case = self._case(db, request.case_id)
            if case.revision != request.revision:
                raise LedgerRuleError("STALE_CASE", "The case changed; obtain fresh scoped approval.")
            if case.owner != request.actor:
                raise LedgerRuleError("WRONG_OWNER", "This fixture actor does not own current automation.")
            if case.active_command is not None:
                raise LedgerRuleError("UNRESOLVED_COMMAND", "Recover the original intent before another mutation.")
            approval = db.execute("SELECT * FROM approvals WHERE approval_id=?",
                                  (request.approval_id,)).fetchone()
            if approval is None or not self._approval_matches(approval, request) or approval["used_by"]:
                raise LedgerRuleError("APPROVAL_BINDING", "A matching unused trusted approval is required.")
            now = self.clock()
            _integer(now)
            if now >= approval["expires_at"]:
                raise LedgerRuleError("APPROVAL_EXPIRED", "Do not start a new intent with expired approval.")
            target, payload = self._payload(case.evidence, request.operation)
            if db.execute("SELECT 1 FROM commands WHERE case_id=? AND operation=? AND target_ref=?"
                          " AND state NOT IN (?,?)", (request.case_id, request.operation.value, target,
                          CommandState.SUPERSEDED.value, CommandState.REJECTED.value)).fetchone():
                raise LedgerRuleError("TARGET_ALREADY_RECORDED", "Use the existing target outcome, not a fresh key.")
            command_id = uuid4().hex
            accepted_revision = case.revision + 1
            db.execute("INSERT INTO commands VALUES (?,?,?,?,?,?,?,?,?,NULL,NULL)",
                       (command_id, request.case_id, request.key, encoded, accepted_revision,
                        request.operation.value, target, json.dumps(payload, sort_keys=True),
                        CommandState.QUEUED.value))
            db.execute("UPDATE approvals SET used_by=? WHERE approval_id=?",
                       (command_id, request.approval_id))
            changed = db.execute(
                "UPDATE cases SET revision=?,active_command=? WHERE case_id=? AND revision=?",
                (accepted_revision, command_id, request.case_id, request.revision),
            ).rowcount
            if changed != 1:
                raise LedgerRuleError("RESERVATION_CONFLICT", "The case reservation did not commit; retry from readback.")
            return self._read_command(db, command_id)

    def claim_dispatch(self, command_id: str) -> DispatchDecision:
        """Claim once after revalidation; never blindly redispatch uncertain work."""
        with self._write() as db:
            command = self._read_command(db, command_id)
            if command.state is not CommandState.QUEUED:
                return DispatchDecision(False, command, "RECOVER_OR_KEEP_TERMINAL")
            case = self._case(db, command.request.case_id)
            approval = db.execute("SELECT * FROM approvals WHERE approval_id=?",
                                  (command.request.approval_id,)).fetchone()
            now = self.clock()
            _integer(now)
            reason = None
            if case.active_command != command_id or case.revision != command.accepted_revision:
                reason = "CASE_CHANGED_BEFORE_DISPATCH"
            elif case.owner != command.request.actor:
                reason = "OWNER_CHANGED_BEFORE_DISPATCH"
            elif approval is None or not self._approval_matches(approval, command.request) or (
                approval["used_by"] != command_id or now >= approval["expires_at"]
            ):
                reason = "APPROVAL_NO_LONGER_USABLE"
            else:
                try:
                    target, payload = self._payload(case.evidence, command.request.operation)
                    if target != command.target_ref or payload != command.payload:
                        reason = "FROZEN_PAYLOAD_CHANGED"
                except LedgerRuleError as error:
                    reason = error.code
            if reason is not None:
                db.execute("UPDATE commands SET state=?,reason=? WHERE command_id=?",
                           (CommandState.SUPERSEDED.value, reason, command_id))
                if case.active_command == command_id:
                    db.execute("UPDATE cases SET active_command=NULL,revision=revision+1 WHERE case_id=?",
                               (case.case_id,))
                return DispatchDecision(False, self._read_command(db, command_id), reason)
            db.execute("UPDATE commands SET state=? WHERE command_id=?",
                       (CommandState.DISPATCHING.value, command_id))
            return DispatchDecision(True, self._read_command(db, command_id), "LOCAL_DISPATCH_CLAIM")

    def mark_unknown(self, command_id: str) -> Command:
        """Retain the reservation after fictional dispatch with a lost result."""
        with self._write() as db:
            command = self._read_command(db, command_id)
            if command.state is CommandState.UNKNOWN:
                return command
            if command.state is not CommandState.DISPATCHING:
                raise LedgerRuleError("INVALID_TRANSITION", "Only dispatched work can become outcome-unknown.")
            db.execute("UPDATE commands SET state=? WHERE command_id=?",
                       (CommandState.UNKNOWN.value, command_id))
            return self._read_command(db, command_id)

    def record_fixture_receipt(self, command_id: str, *, target_ref: str, provider_ref: str,
                               outcome: Literal["confirmed", "rejected_final"]) -> Command:
        """Bind preverified synthetic readback; does not verify a real provider."""
        _identifier(provider_ref)
        if outcome not in {"confirmed", "rejected_final"}:
            raise LedgerRuleError("NONTERMINAL_RECEIPT", "Not-found or timeout is not a definitive outcome.")
        state = CommandState.CONFIRMED if outcome == "confirmed" else CommandState.REJECTED
        with self._write() as db:
            command = self._read_command(db, command_id)
            if target_ref != command.target_ref:
                raise LedgerRuleError("RECEIPT_BINDING", "Receipt target differs from the original frozen intent.")
            if command.state in {CommandState.CONFIRMED, CommandState.REJECTED}:
                if command.state is not state or command.provider_ref != provider_ref:
                    raise LedgerRuleError("RECEIPT_CONFLICT", "A terminal fixture outcome cannot be overwritten.")
                return command
            if command.state not in {CommandState.DISPATCHING, CommandState.UNKNOWN}:
                raise LedgerRuleError("INVALID_TRANSITION", "Receipt needs an original dispatched intent.")
            case = self._case(db, command.request.case_id)
            if case.active_command != command_id:
                raise LedgerRuleError("ACTIVE_INTENT_CONFLICT", "Reconcile the case pointer before recording outcome.")
            db.execute("UPDATE commands SET state=?,provider_ref=? WHERE command_id=?",
                       (state.value, provider_ref, command_id))
            db.execute("UPDATE cases SET active_command=NULL,revision=revision+1 WHERE case_id=?",
                       (case.case_id,))
            return self._read_command(db, command_id)
