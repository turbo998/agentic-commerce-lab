"""Evidence-preservation tests for the synthetic architecture card renderer."""

import copy
import unittest

from scripts.commerce_selection_cards import KINDS, METRICS, render_report


def report_fixture():
    return {
        "title": {"zh-CN": "选型", "en": "Selection"},
        "report_type": "architecture_readiness",
        "provenance": "synthetic",
        "independently_reproduced": False,
        "measurement_status": "not_measured",
        "metrics": {name: None for name in METRICS},
        "sources": [{"label": "Official source", "url": "https://docs.stripe.com/refunds"}],
        "cards": [{
            "kind": kind,
            "eyebrow": kind.upper(),
            "headline": {"zh-CN": "授权与执行分离", "en": "Separate approval and execution"},
            "paragraphs": {"zh-CN": ["未测"], "en": ["not_measured"]},
        } for kind in KINDS],
    }


class CommerceSelectionCardsTests(unittest.TestCase):
    def test_null_metrics_are_visible_without_fabricated_bars(self):
        payload = report_fixture()
        payload["cards"][5]["table"] = {
            "headers": {"zh-CN": ["指标", "结果"], "en": ["Metric", "Result"]},
            "rows": {"zh-CN": [["时延", None]], "en": [["Latency", None]]},
        }
        for language in ("zh-CN", "en"):
            rendered = render_report(payload, language)
            self.assertEqual(rendered.count("<article "), 7)
            self.assertIn("7 / 7", rendered)
            self.assertIn("<td>not_measured</td>", rendered)
            self.assertNotIn("0 ms", rendered)
            self.assertNotIn("style='width:", rendered)
            self.assertIn("default-src 'none'; style-src 'unsafe-inline'", rendered)
            self.assertIn(f"lang='{language}'", rendered)

    def test_commercial_claims_cannot_be_silently_coerced(self):
        for name, value in [
            ("measurement_status", "measured"), ("provenance", "measured"),
            ("independently_reproduced", True),
        ]:
            with self.subTest(name=name):
                payload = report_fixture()
                payload[name] = value
                with self.assertRaises(ValueError):
                    render_report(payload, "en")
        payload = report_fixture()
        payload["metrics"]["p95_latency_ms"] = 0
        with self.assertRaises(ValueError):
            render_report(payload, "en")

    def test_seven_card_contract_and_table_shape_are_enforced(self):
        payload = report_fixture()
        for cards in (payload["cards"][:-1], list(reversed(payload["cards"]))):
            changed = copy.deepcopy(payload)
            changed["cards"] = cards
            with self.assertRaises(ValueError):
                render_report(changed, "en")
        payload["cards"][2]["table"] = {
            "headers": {"en": ["Task", "Status"]},
            "rows": {"en": [["Only one cell"]]},
        }
        with self.assertRaises(ValueError):
            render_report(payload, "en")

    def test_source_and_content_do_not_introduce_executable_markup(self):
        payload = report_fixture()
        payload["cards"][0]["paragraphs"]["en"] = ["<script>alert(1)</script>"]
        rendered = render_report(payload, "en")
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        for url in ("javascript:alert(1)", "https://user:secret@example.com/"):
            payload["sources"][0]["url"] = url
            with self.assertRaises(ValueError):
                render_report(payload, "en")


if __name__ == "__main__":
    unittest.main()
