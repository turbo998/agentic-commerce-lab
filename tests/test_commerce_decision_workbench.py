"""Focused tests for declared-scenario rendering and safe offline product assets."""

import copy
import unittest

from scripts.commerce_decision_workbench import render_workbench


class DecisionWorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.payload = {
            "title": "采购 / Procurement", "finding": "Cart is not a PO",
            "provenance": "synthetic", "measurement_status": "not_measured",
            "boundary": "Approval and payment are separate",
            "icon_product": "Microsoft Dynamics 365 Supply Chain Management",
            "scenarios": [{"label": "Pending", "input": "cart=true; approved=false",
                           "decision": "No PO", "reason": "Await actual approval"}],
        }
        self.icon = b"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1 1'><path d='M0 0'/></svg>"

    def test_native_radio_routes_to_declared_panel_without_scripts(self):
        result = render_workbench(self.payload, self.icon)
        self.assertIn("main:has(#s1:checked) #p1{display:block}", result)
        self.assertIn("No PO", result)
        self.assertIn("not_measured", result)
        self.assertNotIn("<script", result)
        self.assertIn("img-src data:", result)
        self.assertIn("@supports not selector(:has(*))", result)

    def test_scenario_text_is_escaped_and_measurement_claims_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["scenarios"][0]["decision"] = "<img onerror='x'>"
        result = render_workbench(payload, self.icon)
        self.assertNotIn("<img onerror", result)
        payload["measurement_status"] = "measured"
        with self.assertRaises(ValueError):
            render_workbench(payload, self.icon)
        payload = copy.deepcopy(self.payload)
        payload["icon_product"] = "Some other vendor"
        with self.assertRaises(ValueError):
            render_workbench(payload, self.icon)
        payload.pop("icon_product")
        self.assertNotIn("<img ", render_workbench(payload, self.icon))

    def test_product_asset_rejects_executable_or_external_content(self):
        for body in (b"<script/>", b"<image href='https://example.com'/>",
                     b"<path onclick='x'/>", b"<foreignObject/>"):
            icon = b"<svg xmlns='http://www.w3.org/2000/svg'>" + body + b"</svg>"
            with self.subTest(body=body), self.assertRaises(ValueError):
                render_workbench(self.payload, icon)
