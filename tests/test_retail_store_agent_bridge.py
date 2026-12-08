"""Deterministic test suite for Omnichannel Retail End-to-End AI Fusion Bridge."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

from lab.retail_store_agent_bridge import (
    ExternalWorldWebIQAdapter,
    RetailReplenishmentOrchestrator,
    RetailerFabricSimulator,
    StoreAgentClient,
    SupplierDatabricksShareSimulator,
    start_bridge_server,
)


def test_five_act_happy_path_end_to_end() -> None:
    orch = RetailReplenishmentOrchestrator(mode="offline")
    state = orch.build_full_state(
        scenario="no_stock",
        viewer_role="retailer_partner",
        simulate_recall=False,
        simulate_overbill=False,
        simulate_wrong_shelf=False,
    )

    assert state["ok"] is True
    assert state["mode"] == "offline"

    # Act 1: Store Agent snapshot grounded in v1.7.0 schema
    act1 = state["act1_store_voice"]
    assert act1["store"]["id"] == "demo-store-014"
    assert act1["store"]["shelves_count"] == 10
    assert act1["store"]["skus_count"] == 30
    assert act1["store"]["esl_tags_count"] == 210
    assert act1["exception"]["sku_id"] == "sparkling-water500"
    assert act1["exception"]["shelf_id"] == "aisleA2"
    assert act1["exception"]["backroom_units"] == 0
    assert set(act1["decision_rules"].keys()) == {
        "shelf_empty",
        "stock_available",
        "fresh_evidence",
        "in_scope",
    }
    assert act1["decision_rules"]["stock_available"]["passed"] is False
    assert act1["recommended_action_mode"] == "ESCALATE_CROSS_ORG_REPLENISHMENT"
    assert len(act1["verification_events"]) == 9

    # Act 2: Web IQ strictly external world
    act2 = state["act2_webiq_external"]
    assert act2["scope"] == "external_public_web_only"
    assert act2["recall_status"] == "CLEAR"
    assert act2["ap2_circuit_breaker_tripped"] is False
    assert act2["demand_multiplier"] == 2.4
    assert act2["injection_scrubbing"]["injection_detected"] is True
    assert "[REDACTED_PROMPT_INJECTION]" in act2["injection_scrubbing"]["sanitized_excerpt"]
    assert len(act2["sources"]) >= 4

    # Act 3: Retailer Microsoft Fabric
    act3 = state["act3_retailer_fabric"]
    assert act3["warehouse_system"] == "Microsoft Fabric"
    assert act3["requires_supplier_replenishment"] is True
    assert act3["onelake_shortcut"]["data_copied_bytes"] == 0
    assert act3["onelake_inventory"]["regional_dc_units"] == 48
    assert len(act3["onelake_inventory"]["nearby_stores"]) == 5

    # Act 4: Supplier Azure Databricks
    act4 = state["act4_supplier_databricks"]
    assert act4["warehouse_system"] == "Azure Databricks (Delta Sharing)"
    assert act4["unity_catalog_masking_active"] is True
    assert act4["primary_depot_delay_hours"] == 17.3
    assert act4["authorized_atp_cases"] == 1460
    assert act4["estimated_eta_hours"] == 3.5

    # Act 5: AP2 draft + B2B 3-Way Match + Store Agent refill verification
    act5 = state["act5_commerce_settlement"]
    assert act5["proposal"]["status"] == "DRAFT_PENDING_HUMAN_APPROVAL"
    assert act5["proposal"]["approval_required"] is True
    assert act5["proposal"]["write_executed"] is False
    assert act5["b2b_three_way_match"]["settlement_approved"] is True
    assert act5["b2b_three_way_match"]["decision_code"] == "THREE_WAY_MATCH_PARTIAL_CAPTURE_APPROVED"
    assert act5["dynamic_discounting"]["take_early_discount"] is True
    assert act5["dynamic_discounting"]["implied_apr_pct"] == 37.2449
    assert act5["store_verification"]["verified"] is True
    assert act5["store_verification"]["decision_code"] == "REFILL_VERIFIED"
    assert act5["inspection_not_refill_proof"]["verified"] is False
    assert act5["inspection_not_refill_proof"]["decision_code"] == "INSPECTION_IS_NOT_REFILL"

    # Outcomes cleanly separate Measured vs Modeled
    assert state["outcomes"]["measured"]["provenance"] == "measured_deterministic_runtime"
    assert state["outcomes"]["modeled"]["provenance"] == "modeled_scenario_projection_not_retailer_benchmark"


def test_store_agent_scenarios_and_verification_invariants() -> None:
    client = StoreAgentClient(mode="offline")

    normal = client.get_snapshot(scenario="normal")
    assert normal["exception"]["sku_id"] == "oat-drink1L"
    assert normal["exception"]["shelf_id"] == "aisleA3"
    assert normal["exception"]["backroom_units"] == 12
    assert normal["decision_rules"]["fresh_evidence"]["passed"] is True
    assert normal["decision_rules"]["stock_available"]["passed"] is True
    assert normal["recommended_action_mode"] == "APPROVE_BACKROOM_REFILL"

    stale = client.get_snapshot(scenario="stale")
    assert stale["exception"]["evidence_age_seconds"] > 900
    assert stale["decision_rules"]["fresh_evidence"]["passed"] is False
    assert stale["recommended_action_mode"] == "INSPECT_FIRST"

    # Store Agent verification invariant checks
    assert client.verify_event("refill-1007", expected_action="refill")["verified"] is True
    assert client.verify_event("refill-1009", expected_action="refill")["verified"] is True

    # "A verified inspection is not a verified refill"
    insp_as_refill = client.verify_event("inspection-1007", expected_action="refill")
    assert insp_as_refill["verified"] is False
    assert insp_as_refill["decision_code"] == "INSPECTION_IS_NOT_REFILL"
    assert "not a verified refill" in insp_as_refill["invariant"]
    assert client.verify_event("inspection-1007", expected_action="inspection")["verified"] is True

    # Reject wrong-shelf, early, and older events
    for bad_id in (
        "wrong-shelf-refill-1007",
        "early-refill-1005",
        "older-refill-1000",
        "wrong-store-refill-1007",
        "wrong-sku-refill-1007",
        "wrong-episode-refill-1007",
    ):
        res = client.verify_event(bad_id, expected_action="refill")
        assert res["verified"] is False


def test_webiq_external_only_scope_and_recall_ap2_circuit_breaker() -> None:
    adapter = ExternalWorldWebIQAdapter(live_mode=False)
    clear = adapter.query_external_signals(simulate_recall=False)
    assert clear["scope"] == "external_public_web_only"
    assert clear["ap2_circuit_breaker_tripped"] is False
    assert clear["recall_status"] == "CLEAR"

    recalled = adapter.query_external_signals(simulate_recall=True)
    assert recalled["scope"] == "external_public_web_only"
    assert recalled["recall_status"] == "RECALL_ACTIVE"
    assert recalled["ap2_circuit_breaker_tripped"] is True

    orch = RetailReplenishmentOrchestrator(mode="offline")
    blocked_state = orch.build_full_state(simulate_recall=True)
    assert blocked_state["act5_commerce_settlement"]["proposal"]["status"] == "BLOCKED_BY_AP2_RECALL_BREAKER"
    assert blocked_state["act5_commerce_settlement"]["dynamic_discounting"]["take_early_discount"] is False


def test_databricks_unity_catalog_tenant_isolation_and_masking() -> None:
    sim = SupplierDatabricksShareSimulator()

    retailer_view = sim.query_supplier_share(viewer_role="retailer_partner")
    assert retailer_view["unity_catalog_masking_active"] is True
    shared_row = retailer_view["shared_row"]
    assert "***" in shared_row["dispatch_contact"]
    # Strictly absent: supplier cost, margin, and rival allocations
    assert "supplier_unit_cost_cents" not in shared_row
    assert "supplier_gross_margin_pct" not in shared_row
    assert "other_retailer_allocations" not in shared_row

    supplier_view = sim.query_supplier_share(viewer_role="supplier_ops")
    assert supplier_view["unity_catalog_masking_active"] is False
    ops_row = supplier_view["shared_row"]
    assert "***" not in ops_row["dispatch_contact"]
    assert ops_row["supplier_unit_cost_cents"] == 1320
    assert len(ops_row["other_retailer_allocations"]) == 2


def test_b2b_three_way_match_overbill_and_wrong_shelf_fault_toggles() -> None:
    orch = RetailReplenishmentOrchestrator(mode="offline")
    fault_state = orch.build_full_state(
        simulate_overbill=True,
        simulate_wrong_shelf=True,
    )

    match = fault_state["act5_commerce_settlement"]["b2b_three_way_match"]
    assert match["settlement_approved"] is False
    assert match["approved_partial_capture_minor"] == 0
    assert any("UNFULFILLED_BACKORDER_CAPTURE_VIOLATION" in r for r in match["reasons"])
    assert any("THREE_WAY_MATCH_UNIT_PRICE_DRIFT" in r for r in match["reasons"])
    assert fault_state["act5_commerce_settlement"]["dynamic_discounting"]["take_early_discount"] is False

    verif = fault_state["act5_commerce_settlement"]["store_verification"]
    assert verif["verified"] is False
    assert verif["decision_code"] == "WRONG_SHELF_MISMATCH"


def test_voice_tool_contract_enforces_readonly_and_no_write_execution() -> None:
    orch = RetailReplenishmentOrchestrator(mode="offline")

    t1 = orch.execute_voice_tool("inspect_store_shelf", {"sku_or_shelf": "aisleA3", "scenario": "normal"})
    assert t1["ok"] is True
    assert t1["read_only"] is True
    assert t1["store_id"] == "demo-store-014"
    assert t1["sku_id"] == "oat-drink1L"
    assert t1["freshness_threshold_seconds"] == 900

    t2 = orch.execute_voice_tool(
        "query_external_retail_signals",
        {"location": "Shanghai Pudong", "sku_name": "Sparkling Water 500ml", "simulate_recall": False},
    )
    assert t2["ok"] is True
    assert t2["scope"] == "external_public_web_only"
    assert t2["read_only"] is True
    assert t2["ap2_circuit_breaker_tripped"] is False

    t3 = orch.execute_voice_tool(
        "query_cross_org_inventory",
        {"sku_id": "sparkling-water500", "viewer_role": "retailer_partner"},
    )
    assert t3["ok"] is True
    assert t3["read_only"] is True
    assert t3["retailer_fabric"]["warehouse_system"] == "Microsoft Fabric"
    assert t3["supplier_databricks"]["warehouse_system"] == "Azure Databricks (Delta Sharing)"
    assert t3["supplier_databricks"]["unity_catalog_masking_active"] is True

    t4_ok = orch.execute_voice_tool(
        "draft_replenishment_proposal",
        {"sku_id": "sparkling-water500", "quantity_cases": 20, "destination_store": "demo-store-014"},
    )
    assert t4_ok["ok"] is True
    assert t4_ok["status"] == "DRAFT_PENDING_HUMAN_APPROVAL"
    assert t4_ok["approval_required"] is True
    assert t4_ok["write_executed"] is False
    assert t4_ok["action_hash"].startswith("sha256:")

    t4_blocked = orch.execute_voice_tool(
        "draft_replenishment_proposal",
        {
            "sku_id": "sparkling-water500",
            "quantity_cases": 20,
            "destination_store": "demo-store-014",
            "simulate_recall": True,
        },
    )
    assert t4_blocked["ok"] is True
    assert t4_blocked["status"] == "BLOCKED_BY_AP2_RECALL_BREAKER"
    assert t4_blocked["approval_required"] is True
    assert t4_blocked["write_executed"] is False


def test_local_http_bridge_server_routes() -> None:
    server = start_bridge_server(host="127.0.0.1", port=0, mode="offline")
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{port}"

        with urllib.request.urlopen(f"{base}/api/retail-bridge/health", timeout=5) as resp:
            assert resp.status == 200
            assert resp.headers.get("Access-Control-Allow-Origin") == "*"
            health = json.loads(resp.read().decode("utf-8"))
            assert health["ok"] is True
            assert health["webiq_scope"] == "external_public_web_only"

        with urllib.request.urlopen(
            f"{base}/api/retail-bridge/state?mode=offline&scenario=no_stock&viewer_role=retailer_partner&simulate_recall=1&simulate_overbill=1&simulate_wrong_shelf=1",
            timeout=5,
        ) as resp:
            assert resp.status == 200
            st = json.loads(resp.read().decode("utf-8"))
            assert st["controls"]["simulate_recall"] is True
            assert st["act5_commerce_settlement"]["proposal"]["status"] == "BLOCKED_BY_AP2_RECALL_BREAKER"
            assert st["act5_commerce_settlement"]["b2b_three_way_match"]["settlement_approved"] is False
            assert st["act5_commerce_settlement"]["store_verification"]["verified"] is False

        req = urllib.request.Request(
            f"{base}/api/retail-bridge/voice-tool",
            data=json.dumps(
                {
                    "tool": "draft_replenishment_proposal",
                    "arguments": {"sku_id": "sparkling-water500", "quantity_cases": 24},
                }
            ).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.status == 200
            voice_res = json.loads(resp.read().decode("utf-8"))
            assert voice_res["status"] == "DRAFT_PENDING_HUMAN_APPROVAL"
            assert voice_res["write_executed"] is False
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
