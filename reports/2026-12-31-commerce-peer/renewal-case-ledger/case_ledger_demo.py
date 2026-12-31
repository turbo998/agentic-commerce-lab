"""Seal or re-verify local functional observations, never a provider benchmark."""

import argparse
import hashlib
import io
import json
import platform
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from case_ledger import CaseLedger, Evidence, LedgerRuleError, Operation, Request
from test_case_ledger import CaseLedgerTests


HERE = Path(__file__).resolve().parent


def _paid_fixture() -> Evidence:
    return Evidence(billing="paid", grant_active=True, projection_missing=True,
                    runtime_allowed=True, grant_ref="grant-demo", draft_ref="draft-demo")


def _request(case_id: str, key: str = "request", *, approval_id: str = "approval",
             revision: int = 1, actor: Literal["automation", "human"] = "automation",
             operation: Operation = Operation.REPAIR) -> Request:
    return Request(case_id, key, revision, actor, operation, approval_id)


def observe_local_scenarios() -> dict[str, object]:
    """Run independent temporary SQLite fixtures and return actual local outcomes."""
    with tempfile.TemporaryDirectory(prefix="commerce-case-proof-") as directory:
        path = Path(directory) / "cases.sqlite"
        ledger = CaseLedger(path, clock=lambda: 1000)
        evidence = _paid_fixture()
        ledger.create_fixture_case("race", evidence)
        base = _request("race", approval_id="race-approval")
        ledger.approve_fixture(base.approval_id, base, expires_at=2000)
        barrier = threading.Barrier(8)

        def propose(index: int) -> str:
            barrier.wait(timeout=10)
            try:
                ledger.submit(replace(base, key=f"race-{index}"))
                return "accepted"
            except LedgerRuleError as error:
                if error.code != "STALE_CASE":
                    raise
                return error.code

        with ThreadPoolExecutor(max_workers=8) as executor:
            outcomes = list(executor.map(propose, range(8)))
        race = {"parallel_submissions": len(outcomes), "accepted_commands": outcomes.count("accepted"),
                "stale_rejections": outcomes.count("STALE_CASE"),
                "outbox_rows": len(ledger.commands("race"))}
        if race != {"parallel_submissions": 8, "accepted_commands": 1,
                    "stale_rejections": 7, "outbox_rows": 1}:
            raise AssertionError(f"Concurrent local admission invariant failed: {race}")

        ledger.create_fixture_case("queued-handoff", evidence)
        pending = _request("queued-handoff", approval_id="queued-approval")
        ledger.approve_fixture(pending.approval_id, pending, expires_at=2000)
        queued = ledger.submit(pending)
        same = ledger.submit(pending)
        replay = {"same_command_reused": same.command_id == queued.command_id,
                  "outbox_rows": len(ledger.commands("queued-handoff"))}
        ledger.revise_fixture("queued-handoff", expected_revision=2, owner="human", evidence=evidence)
        blocked = ledger.claim_dispatch(queued.command_id)
        before_dispatch = {"dispatch_allowed": blocked.allow_dispatch, "command_state": blocked.command.state.value,
                           "owner_preserved": ledger.read_case("queued-handoff").owner,
                           "unsent_reservation_released": ledger.read_case("queued-handoff").active_command is None}

        ledger.create_fixture_case("inflight-handoff", evidence)
        original = _request("inflight-handoff", approval_id="inflight-approval")
        ledger.approve_fixture(original.approval_id, original, expires_at=2000)
        inflight = ledger.submit(original)
        if not ledger.claim_dispatch(inflight.command_id).allow_dispatch:
            raise AssertionError("Fixture dispatch was not claimed.")
        ledger.mark_unknown(inflight.command_id)
        ledger.revise_fixture("inflight-handoff", expected_revision=2, owner="human", evidence=evidence)
        reopened = CaseLedger(path, clock=lambda: 1000)
        retained = reopened.read_case("inflight-handoff").active_command == inflight.command_id
        state_after_restart = reopened.commands("inflight-handoff")[0].state.value
        fresh = _request("inflight-handoff", "new-key", approval_id="human-approval",
                         revision=3, actor="human")
        reopened.approve_fixture(fresh.approval_id, fresh, expires_at=2000)
        try:
            reopened.submit(fresh)
        except LedgerRuleError as error:
            fresh_result = error.code
        else:
            raise AssertionError("An unresolved original intent was bypassed.")
        receipt = reopened.record_fixture_receipt(
            inflight.command_id, target_ref=inflight.target_ref,
            provider_ref="fixture-original-readback", outcome="confirmed",
        )
        recovery = {"state_after_restart": state_after_restart, "active_intent_retained": retained,
                    "fresh_key_result": fresh_result, "late_fixture_receipt_state": receipt.state.value,
                    "original_target_preserved": receipt.target_ref == inflight.target_ref,
                    "current_owner_after_readback": reopened.read_case("inflight-handoff").owner}

        reopened.create_fixture_case("paid-recharge", evidence)
        recharge = _request("paid-recharge", approval_id="charge-approval", operation=Operation.CHARGE)
        reopened.approve_fixture(recharge.approval_id, recharge, expires_at=2000)
        try:
            reopened.submit(recharge)
        except LedgerRuleError as error:
            charge_result = error.code
        else:
            raise AssertionError("Paid-renewal fixture admitted a new charge.")
        paid = {"result": charge_result, "outbox_rows": len(reopened.commands("paid-recharge"))}
        observations = {"concurrent_proposals": race, "same_key_replay": replay,
                        "handoff_before_dispatch": before_dispatch,
                        "handoff_after_dispatch_restart": recovery, "paid_recharge": paid}
        if replay != {"same_command_reused": True, "outbox_rows": 1} or (
            blocked.allow_dispatch or not before_dispatch["unsent_reservation_released"]
            or before_dispatch["owner_preserved"] != "human"
            or recovery["state_after_restart"] != "outcome_unknown"
            or not retained or fresh_result != "UNRESOLVED_COMMAND"
            or recovery["current_owner_after_readback"] != "human"
            or receipt.target_ref != inflight.target_ref
            or paid != {"result": "ALREADY_PAID", "outbox_rows": 0}
        ):
            raise AssertionError(f"Local recovery invariants failed: {observations}")
        return observations


def build_proof() -> dict[str, object]:
    """Run checks and bind observations to the three source files, without DB export."""
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=0).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(CaseLedgerTests)
    )
    if not result.wasSuccessful() or result.skipped or result.expectedFailures:
        raise RuntimeError("Local ledger checks failed:\n" + log.getvalue())
    sources = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
               for name in ("case_ledger.py", "test_case_ledger.py", "case_ledger_demo.py")}
    return {
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "provenance": "synthetic_inputs_observed_local_functional_results",
        "source_sha256": sources,
        "checks": {"run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors)},
        "observations": observe_local_scenarios(),
        "boundary": "Single-tenant fixture labels, local SQL only. No auth provider, LLM, workflow-engine deployment, payment/ERP/CRM adapter, or distributed exactly-once proof.",
        "database": "Unique owned temporary directories, closed and removed; no runtime DB exported.",
        "commercial_metrics": {"conversion_lift_pct": None, "p95_latency_ms": None, "payment_success_pct": None},
    }


def main() -> None:
    """Create an exclusive sealed proof, or verify its source binding and invariants."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--verify", type=Path)
    args = parser.parse_args()
    proof = build_proof()
    if args.verify:
        expected = json.loads(args.verify.read_text(encoding="utf-8"))
        for key in ("source_sha256", "checks", "observations", "commercial_metrics"):
            if expected[key] != proof[key]:
                raise RuntimeError(f"Sealed proof mismatch for {key}; do not overwrite the historical proof.")
        sys.stdout.write(json.dumps({"status": "verified_local_only", "checks": proof["checks"],
                                     "observations": proof["observations"]}, ensure_ascii=False) + "\n")
    else:
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(proof, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        sys.stdout.write(json.dumps({"status": "sealed_local_only", "checks": proof["checks"],
                                     "observations": proof["observations"]}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
