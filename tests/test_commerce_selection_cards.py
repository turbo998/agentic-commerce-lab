"""Evidence-preservation tests for the synthetic architecture card renderer."""

import copy
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

from scripts.commerce_selection_cards import KINDS, METRICS, render_report, render_workbench


class MarkupStructure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.rounds = []
        self.headings = 0
        self.asides = 0

    def handle_starttag(self, tag, attrs):
        if tag == "article":
            self.rounds.append(int(dict(attrs)["data-round"]))
        self.headings += tag == "h2"
        self.asides += tag == "aside"
        if tag not in {"meta", "link", "br", "hr", "img", "input", "source", "wbr"}:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            raise ValueError(f"Unbalanced HTML: closing {tag}, stack {self.stack}")
        self.stack.pop()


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


    def test_workbench_has_balanced_unique_round_entries_in_both_languages(self):
        topics = [{
            "round": index, "key": key,
            "category": "commerce" if key == "retail" else "enterprise",
            "headline": {"zh-CN": key, "en": key},
            "summary": {"zh-CN": "not_measured", "en": "not_measured"},
            "faq": {"zh-CN": f"docs/{key}-faq.md", "en": f"docs/{key}-faq.en.md"},
        } for index, key in enumerate(("retail", "procurement"), 1)]
        root = Path(__file__).resolve().parents[1]
        for language, filename, suffix in [
            ("zh-CN", "index.html", ""), ("en", "index.en.html", ".en"),
        ]:
            catalog = root / "docs" / "research" / (
                f"2026-12-20-commercial-agent-selection-index{suffix}.md"
            )
            rounds = re.findall(r"^\|\s*(\d+)\s*\|", catalog.read_text(encoding="utf-8"), re.M)
            for content, expected in [
                (render_workbench(topics, language, shift_date="2026-12-20"), [1, 2]),
                ((root / "reports" / "2026-12-20-commerce-selection" / filename).read_text(
                    encoding="utf-8"), [int(item) for item in rounds]),
            ]:
                reader = MarkupStructure()
                reader.feed(content)
                self.assertEqual(reader.stack, [])
                self.assertEqual(reader.rounds, expected)
                self.assertEqual(reader.headings, len(expected))
                self.assertEqual(reader.asides, 2)

    def test_workbench_rejects_duplicate_rounds_and_invalid_keys(self):
        topic = {"round": 1, "key": "retail", "category": "commerce",
                 "headline": {"en": "Retail"}, "summary": {"en": "not_measured"},
                 "faq": {"en": "docs/retail-faq.en.md"}}
        for topics in [
            [], [topic, topic], [topic, dict(topic, round=2)],
            [dict(topic, key="../retail")],
            [dict(topic, category="unreviewed")],
        ]:
            with self.subTest(topics=topics), self.assertRaises(ValueError):
                render_workbench(topics, "en", shift_date="2026-12-20")

    def test_native_filters_use_actual_topic_categories_without_scripts(self):
        topic = {"round": 1, "key": "retail", "category": "commerce",
                 "headline": {"en": "Retail"}, "summary": {"en": "not_measured"},
                 "faq": {"en": "docs/retail-faq.en.md"}}
        rendered = render_workbench([topic], "en", shift_date="2026-12-20")
        self.assertIn("All (1)", rendered)
        self.assertIn("Retail / travel / returns (1)", rendered)
        self.assertIn("data-category='commerce'", rendered)
        self.assertIn("main:has(#filter-commerce:checked)", rendered)
        self.assertIn("id='filter-enterprise' disabled", rendered)
        self.assertIn("<fieldset", rendered)
        self.assertNotIn("<script", rendered)
        self.assertIn("filters are unavailable", rendered)


if __name__ == "__main__":
    unittest.main()
