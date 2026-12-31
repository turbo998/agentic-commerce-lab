"""Offline functional checks for the single-tenant synthetic ledger."""

import sqlite3
import tempfile
import threading
import unittest
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from typing import Literal

from case_ledger import CaseLedger, CommandState, Evidence, LedgerRuleError, Operation, Request


class FixtureClock:
    """Controlled synthetic time, not an external trusted clock."""

    def __init__(self) -> None:
        self.value = 1000

    def __call__(self) -> int:
        return self.value


class CaseLedgerTests(unittest.TestCase):
    """No providers, model calls, identities or financial effects are exercised."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="commerce-case-ledger-")
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "case.sqlite"
        self.clock = FixtureClock()
        self.ledger = CaseLedger(self.path, clock=self.clock)
        self.evidence = Evidence(billing="paid", grant_active=True, projection_missing=True,
                                 runtime_allowed=True, grant_ref="grant-demo", draft_ref="draft-demo")
        self.ledger.create_fixture_case("case-demo", self.evidence)

    def request(self, key: str = "request-1", *, operation: Operation = Operation.REPAIR,
                revision: int = 1, actor: Literal["automation", "human"] = "automation",
                approval_id: str = "approval-1") -> Request:
        """Create a synthetic request without authorizing it."""
        return Request("case-demo", key, revision, actor, operation, approval_id)

    def approve(self, request: Request, *, expires_at: int = 2000) -> None:
        """Insert trusted fixture scope, not real user consent."""
        self.ledger.approve_fixture(request.approval_id, request, expires_at=expires_at)

    def assert_rule(self, code: str, action: Callable[[], object]) -> None:
        """Check an explicit policy rejection and its diagnostic code."""
        with self.assertRaises(LedgerRuleError) as caught:
            action()
        self.assertEqual(caught.exception.code, code)

    def test_submit_claim_and_fixture_receipt_are_distinct(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.assertEqual(command.state, CommandState.QUEUED)
        decision = self.ledger.claim_dispatch(command.command_id)
        self.assertTrue(decision.allow_dispatch)
        self.assertEqual(decision.command.state, CommandState.DISPATCHING)
        self.assertFalse(self.ledger.claim_dispatch(command.command_id).allow_dispatch)
        receipt = self.ledger.record_fixture_receipt(
            command.command_id, target_ref=command.target_ref, provider_ref="fixture-receipt",
            outcome="confirmed",
        )
        self.assertEqual(receipt.state, CommandState.CONFIRMED)
        self.assertIsNone(self.ledger.read_case("case-demo").active_command)

    def test_default_unknown_evidence_never_grants_repair_or_charge(self) -> None:
        self.ledger.revise_fixture("case-demo", expected_revision=1, owner="automation", evidence=Evidence())
        for operation in (Operation.REPAIR, Operation.OFFER, Operation.CHARGE):
            request = self.request(operation.value, operation=operation, revision=2,
                                   approval_id="approval-" + operation.value)
            self.approve(request)
            self.assert_rule("EVIDENCE_REQUIRED", lambda: self.ledger.submit(request))
        self.assertEqual(self.ledger.commands("case-demo"), [])

    def test_approval_scope_does_not_transfer_to_another_operation(self) -> None:
        request = self.request()
        self.approve(request)
        different = replace(request, key="offer-key", operation=Operation.OFFER)
        self.assert_rule("APPROVAL_BINDING", lambda: self.ledger.submit(different))
        self.assert_rule("WRONG_OWNER", lambda: self.ledger.submit(replace(request, actor="human")))

    def test_same_key_replays_original_record_but_changed_request_rejects(self) -> None:
        request = self.request()
        self.approve(request)
        original = self.ledger.submit(request)
        self.clock.value = 2000
        self.assertEqual(self.ledger.submit(request).command_id, original.command_id)
        self.assert_rule("IDEMPOTENCY_CONFLICT",
                         lambda: self.ledger.submit(replace(request, actor="human")))
        self.assertEqual(len(self.ledger.commands("case-demo")), 1)

    def test_eight_concurrent_proposals_admit_one_local_outbox_row(self) -> None:
        self.approve(self.request())
        barrier = threading.Barrier(8)

        def propose(index: int) -> str:
            barrier.wait(timeout=10)
            try:
                self.ledger.submit(self.request(f"race-{index}"))
                return "accepted"
            except LedgerRuleError as error:
                if error.code != "STALE_CASE":
                    raise
                return "stale"

        with ThreadPoolExecutor(max_workers=8) as executor:
            outcomes = list(executor.map(propose, range(8)))
        self.assertEqual(outcomes.count("accepted"), 1)
        self.assertEqual(outcomes.count("stale"), 7)
        self.assertEqual(len(self.ledger.commands("case-demo")), 1)
        self.assertEqual(self.ledger.read_case("case-demo").revision, 2)

    def test_failed_outbox_insert_rolls_back_approval_and_reservation(self) -> None:
        request = self.request()
        self.approve(request)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TRIGGER reject_fixture_insert BEFORE INSERT ON commands
                          BEGIN SELECT RAISE(ABORT, 'fixture insert failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.ledger.submit(request)
        self.assertEqual(self.ledger.read_case("case-demo").revision, 1)
        self.assertIsNone(self.ledger.read_case("case-demo").active_command)
        self.assertEqual(self.ledger.commands("case-demo"), [])
        with closing(sqlite3.connect(self.path)) as db:
            self.assertIsNone(db.execute(
                "SELECT used_by FROM approvals WHERE approval_id=?", (request.approval_id,)
            ).fetchone()[0])

    def test_failed_case_reservation_rolls_back_the_whole_local_admission(self) -> None:
        request = self.request()
        self.approve(request)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TRIGGER ignore_fixture_reservation BEFORE UPDATE OF active_command
                          ON cases BEGIN SELECT RAISE(IGNORE); END""")
        self.assert_rule("RESERVATION_CONFLICT", lambda: self.ledger.submit(request))
        self.assertEqual(self.ledger.commands("case-demo"), [])
        self.assertEqual(self.ledger.read_case("case-demo").revision, 1)

    def test_handoff_before_dispatch_supersedes_unsent_work(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.ledger.revise_fixture("case-demo", expected_revision=2, owner="human", evidence=self.evidence)
        decision = self.ledger.claim_dispatch(command.command_id)
        self.assertFalse(decision.allow_dispatch)
        self.assertEqual(decision.command.state, CommandState.SUPERSEDED)
        case = self.ledger.read_case("case-demo")
        self.assertEqual(case.owner, "human")
        self.assertIsNone(case.active_command)

    def test_inflight_handoff_restart_preserves_unknown_and_original_binding(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.assertTrue(self.ledger.claim_dispatch(command.command_id).allow_dispatch)
        self.ledger.mark_unknown(command.command_id)
        self.ledger.revise_fixture("case-demo", expected_revision=2, owner="human", evidence=self.evidence)
        reopened = CaseLedger(self.path, clock=self.clock)
        self.assertEqual(reopened.commands("case-demo")[0].state, CommandState.UNKNOWN)
        self.assertEqual(reopened.read_case("case-demo").active_command, command.command_id)
        self.assertFalse(reopened.claim_dispatch(command.command_id).allow_dispatch)
        next_request = self.request("new-key", revision=3, actor="human", approval_id="approval-2")
        reopened.approve_fixture("approval-2", next_request, expires_at=2000)
        self.assert_rule("UNRESOLVED_COMMAND", lambda: reopened.submit(next_request))
        self.assert_rule("RECEIPT_BINDING", lambda: reopened.record_fixture_receipt(
            command.command_id, target_ref="wrong-target", provider_ref="fixture-readback",
            outcome="confirmed",
        ))
        reopened.record_fixture_receipt(command.command_id, target_ref=command.target_ref,
                                        provider_ref="fixture-readback", outcome="confirmed")
        self.assertEqual(reopened.read_case("case-demo").owner, "human")
        self.assertIsNone(reopened.read_case("case-demo").active_command)

    def test_process_loss_after_claim_does_not_make_work_dispatchable_again(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.ledger.claim_dispatch(command.command_id)
        reopened = CaseLedger(self.path, clock=self.clock)
        decision = reopened.claim_dispatch(command.command_id)
        self.assertFalse(decision.allow_dispatch)
        self.assertEqual(decision.command.state, CommandState.DISPATCHING)

    def test_paid_renewal_and_unknown_marketing_cannot_be_overridden_by_approval(self) -> None:
        charge = self.request(operation=Operation.CHARGE)
        self.approve(charge)
        self.assert_rule("ALREADY_PAID", lambda: self.ledger.submit(charge))
        offer = self.request("offer", operation=Operation.OFFER, approval_id="offer-approval")
        self.approve(offer)
        self.assert_rule("EVIDENCE_REQUIRED", lambda: self.ledger.submit(offer))
        self.assertEqual(self.ledger.commands("case-demo"), [])

    def test_stale_evidence_invalidates_unconsumed_approval(self) -> None:
        request = self.request()
        self.approve(request)
        self.ledger.revise_fixture("case-demo", expected_revision=1, owner="automation",
                                   evidence=replace(self.evidence, grant_active=False))
        self.assert_rule("STALE_CASE", lambda: self.ledger.submit(request))

    def test_expiry_boundary_and_dispatch_revalidation_do_not_revoke_inflight_work(self) -> None:
        request = self.request()
        self.approve(request)
        self.clock.value = 2000
        self.assert_rule("APPROVAL_EXPIRED", lambda: self.ledger.submit(request))
        self.clock.value = 1000
        command = self.ledger.submit(request)
        self.clock.value = 2000
        self.assertEqual(self.ledger.claim_dispatch(command.command_id).command.state, CommandState.SUPERSEDED)

    def test_expired_inflight_receipt_records_original_fact_without_new_authority(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.ledger.claim_dispatch(command.command_id)
        self.clock.value = 2000
        self.ledger.mark_unknown(command.command_id)
        self.ledger.record_fixture_receipt(command.command_id, target_ref=command.target_ref,
                                           provider_ref="late-fixture", outcome="confirmed")
        revision = self.ledger.read_case("case-demo").revision
        self.ledger.record_fixture_receipt(command.command_id, target_ref=command.target_ref,
                                           provider_ref="late-fixture", outcome="confirmed")
        self.assertEqual(self.ledger.read_case("case-demo").revision, revision)
        self.assert_rule("RECEIPT_CONFLICT", lambda: self.ledger.record_fixture_receipt(
            command.command_id, target_ref=command.target_ref, provider_ref="different",
            outcome="rejected_final",
        ))

    def test_confirmed_target_blocks_a_new_key_even_if_native_projection_is_stale(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.ledger.claim_dispatch(command.command_id)
        self.ledger.record_fixture_receipt(command.command_id, target_ref=command.target_ref,
                                           provider_ref="fixture-confirmed", outcome="confirmed")
        fresh = self.request("different-key", revision=3, approval_id="fresh-approval")
        self.approve(fresh)
        self.assert_rule("TARGET_ALREADY_RECORDED", lambda: self.ledger.submit(fresh))

    def test_confirmed_invoice_cannot_be_charged_again_with_a_new_key(self) -> None:
        unpaid = replace(self.evidence, billing="unpaid", invoice_ref="invoice-demo",
                         amount_minor=12900, currency="USD")
        self.ledger.revise_fixture("case-demo", expected_revision=1, owner="automation", evidence=unpaid)
        request = self.request(operation=Operation.CHARGE, revision=2)
        self.approve(request)
        command = self.ledger.submit(request)
        self.assertTrue(self.ledger.claim_dispatch(command.command_id).allow_dispatch)
        self.ledger.record_fixture_receipt(command.command_id, target_ref="invoice-demo",
                                           provider_ref="fixture-charge", outcome="confirmed")
        fresh = self.request("different-invoice-key", operation=Operation.CHARGE,
                             revision=4, approval_id="invoice-approval-2")
        self.approve(fresh)
        self.assert_rule("TARGET_ALREADY_RECORDED", lambda: self.ledger.submit(fresh))

    def test_receipt_before_dispatch_and_nonterminal_observation_are_rejected(self) -> None:
        request = self.request()
        self.approve(request)
        command = self.ledger.submit(request)
        self.assert_rule("INVALID_TRANSITION", lambda: self.ledger.record_fixture_receipt(
            command.command_id, target_ref=command.target_ref, provider_ref="fixture",
            outcome="confirmed",
        ))
        self.assert_rule("NONTERMINAL_RECEIPT", lambda: self.ledger.record_fixture_receipt(
            command.command_id, target_ref=command.target_ref, provider_ref="fixture",
            outcome="not_found",
        ))


if __name__ == "__main__":
    unittest.main()
