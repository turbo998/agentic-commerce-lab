"""Render bilingual, unmeasured architecture-readiness cards without network access."""

from __future__ import annotations

import argparse
import html
import json
import logging
import re
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import urlsplit

KINDS = ("overview", "case", "matrix", "contract", "robustness", "latency", "readiness")
LANGUAGES = {"zh-CN": "index.html", "en": "index.en.html"}
METRICS = ("conversion_lift_pct", "p95_latency_ms", "payment_success_pct")
CSS = """
*{box-sizing:border-box}body{margin:0;background:#E2E8F0;color:#0F172A;
font-family:"Segoe UI",Aptos,Calibri,sans-serif}main{max-width:932px;margin:auto;padding:16px}
a{color:#1D4ED8}nav{padding:16px;background:white;border-radius:12px}
.card{width:900px;max-width:100%;aspect-ratio:4/5;background:#F8FAFC;margin:24px auto;
border:1px solid #CBD5E1;overflow:hidden;position:relative;container-type:inline-size}
.accent{height:1.111111cqw;background:linear-gradient(90deg,#2563EB,#4F46E5)}
.inner{padding:4.888889cqw;display:flex;flex-direction:column;height:calc(100% - 1.111111cqw)}
.eyebrow{color:#4338CA;font-size:1.555556cqw;font-weight:700;letter-spacing:.08em}
h1{font-size:28px}h2{font-size:4.222222cqw;line-height:1.15;margin:2.222222cqw 0}
.subtitle{font-size:2cqw;line-height:1.5;color:#334155}
.content{flex:1;min-height:0;min-width:0;font-size:2.111111cqw;line-height:1.6;overflow-wrap:anywhere}
.content p{background:#EEF2F6;padding:2.222222cqw;border-radius:1.333333cqw}
table{width:100%;border-collapse:collapse;font-size:1.888889cqw;table-layout:fixed}
th,td{text-align:left;vertical-align:top;padding:1.555556cqw .888889cqw;border-bottom:1px solid #CBD5E1;
overflow-wrap:anywhere}th{font-size:1.555556cqw;color:#334155}
pre{background:#0F172A;color:#F8FAFC;padding:2.666667cqw;border-radius:1.333333cqw;
font:1.888889cqw/1.6 Consolas,"Courier New",monospace;white-space:pre-wrap;overflow-wrap:anywhere}
.workbench{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.333333cqw}
.workbench div{padding:1.777778cqw;background:white;border:1px solid #CBD5E1;border-radius:1.333333cqw}
.fit{display:grid;grid-template-columns:1fr 1fr;gap:1.777778cqw}
.good{background:#DCFCE7;padding:2.222222cqw}.bad{background:#FEE2E2;padding:2.222222cqw}
footer{border-top:1px solid #CBD5E1;padding-top:2cqw;font-size:1.555556cqw;display:flex;
justify-content:space-between;gap:16px}details{background:white;padding:24px}
@media(max-width:940px){main{padding:8px}}
@media print{@page{size:900px 1125px;margin:0}main{padding:0}nav,details{display:none}
.card{margin:0;break-after:page}}
"""


def _mapping(value: object, label: str) -> Mapping[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ValueError(f"{label} must be an object with string keys")
    return value


def _text(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    return html.escape(value, quote=True)


def _list(value: object, label: str) -> list[object]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be an array")
    return value


def _localized(value: object, language: str, label: str) -> str:
    return _text(_mapping(value, label)[language], label)


def _table(value: object, language: str) -> str:
    table = _mapping(value, "table")
    headers = _list(_mapping(table["headers"], "headers")[language], "headers")
    rows = _list(_mapping(table["rows"], "rows")[language], "rows")
    head = "".join(f"<th scope='col'>{_text(cell, 'header')}</th>" for cell in headers)
    body = []
    for row in rows:
        cells = _list(row, "row")
        if len(cells) != len(headers):
            raise ValueError("Table row length does not match the headers")
        body.append("<tr>" + "".join(
            f"<td>{'not_measured' if cell is None else _text(cell, 'cell')}</td>"
            for cell in cells
        ) + "</tr>")
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def render_report(payload: Mapping[str, object], language: str) -> str:
    """Render exactly seven synthetic architecture cards; reject measured KPI claims."""
    if language not in LANGUAGES:
        raise ValueError(f"Unsupported report language: {language}")
    if payload["report_type"] != "architecture_readiness":
        raise ValueError("This renderer is not a model or production benchmark renderer")
    if payload["provenance"] != "synthetic" or payload["independently_reproduced"] is not False:
        raise ValueError("Architecture scenarios must be synthetic and not independently reproduced")
    if payload["measurement_status"] != "not_measured":
        raise ValueError("Commercial outcomes must remain not_measured in this report")
    metrics = _mapping(payload["metrics"], "metrics")
    if set(metrics) != set(METRICS) or any(value is not None for value in metrics.values()):
        raise ValueError("Unmeasured commercial KPI values must be explicit nulls")
    cards = _list(payload["cards"], "cards")
    if len(cards) != 7:
        raise ValueError("A visual report must contain exactly seven cards")
    title = _localized(payload["title"], language, "title")
    sections = []
    for index, (raw, expected_kind) in enumerate(zip(cards, KINDS), 1):
        card = _mapping(raw, "card")
        if card["kind"] != expected_kind:
            raise ValueError(f"Card {index} must have kind {expected_kind}")
        paragraphs = _list(_mapping(card["paragraphs"], "paragraphs")[language], "paragraphs")
        content = "".join(f"<p>{_text(p, 'paragraph')}</p>" for p in paragraphs)
        if "columns" in card:
            columns = _list(_mapping(card["columns"], "columns")[language], "columns")
            content += "<div class='workbench'>" + "".join(
                f"<div>{_text(c, 'column')}</div>" for c in columns
            ) + "</div>"
        if "table" in card:
            content += _table(card["table"], language)
        if "code" in card:
            blocks = _list(_mapping(card["code"], "code")[language], "code")
            content += "".join(f"<pre>{_text(code, 'code')}</pre>" for code in blocks)
        if "good_fit" in card:
            good = _localized(card["good_fit"], language, "good_fit")
            bad = _localized(card["not_for"], language, "not_for")
            content += (f"<div class='fit'><div class='good'><strong>Good fit</strong><p>{good}</p>"
                        f"</div><div class='bad'><strong>Not for</strong><p>{bad}</p></div></div>")
        sections.append(
            f"<article class='card' id='card-{index}'><div class='accent'></div><div class='inner'>"
            f"<header><div class='eyebrow'>{_text(card['eyebrow'], 'eyebrow')}</div>"
            f"<h2>{_localized(card['headline'], language, 'headline')}</h2>"
            "<div class='subtitle'>SYNTHETIC ARCHITECTURE · not_measured · "
            "independently_reproduced=false</div></header>"
            f"<div class='content'>{content}</div><footer><span>{title}</span>"
            f"<span>{index} / 7</span></footer></div></article>"
        )
    sources = []
    for raw in _list(payload["sources"], "sources"):
        source = _mapping(raw, "source")
        url = source["url"]
        if not isinstance(url, str):
            raise ValueError("Source URL must be a string")
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Source URLs must use HTTPS without embedded credentials")
        sources.append(f"<li><a href='{html.escape(url, quote=True)}'>"
                       f"{_text(source['label'], 'source label')}</a></li>")
    peer = "index.en.html" if language == "zh-CN" else "index.html"
    return (
        f"<!doctype html><html lang='{language}'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<meta http-equiv='Content-Security-Policy' content=\"default-src 'none'; "
        "style-src 'unsafe-inline'\">"
        f"<title>{title}</title><style>{CSS}</style></head><body><main>"
        f"<nav><h1>{title}</h1><a href='{peer}'>中文 / English</a> · "
        "<a href='../index.html'>Nightly workbench</a>"
        "<p>Architecture study, not a measured model benchmark. No payment API was executed.</p>"
        f"</nav>{''.join(sections)}<details><summary>Official evidence / 官方证据</summary>"
        f"<ul>{''.join(sources)}</ul></details></main></body></html>\n"
    )


def render_workbench(
    topics: list[Mapping[str, object]], language: str, *, shift_date: str
) -> str:
    """Rebuild a complete directory from ordered topic data, never old HTML fragments."""
    if language not in LANGUAGES or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", shift_date):
        raise ValueError("Workbench requires a supported language and YYYY-MM-DD shift date")
    if not topics:
        raise ValueError("Workbench requires at least one completed topic")
    category_labels = {
        "commerce": ("零售 / 差旅 / 售后", "Retail / travel / returns"),
        "enterprise": ("企业流程 / 采购", "Enterprise / procurement"),
        "payments": ("支付 / 金融", "Payments / finance"),
        "saas": ("SaaS 生命周期", "SaaS lifecycle"),
        "grounding": ("商业接地", "Commercial grounding"),
        "platform": ("平台 / 生产准入", "Platform / production access"),
    }
    category_counts = {category: 0 for category in category_labels}
    keys = []
    articles = []
    for index, topic in enumerate(topics, 1):
        if type(topic["round"]) is not int or topic["round"] != index:
            raise ValueError("Workbench rounds must be unique and ordered from one")
        key = topic["key"]
        if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
            raise ValueError("Workbench topic keys must be lowercase URL slugs")
        if key in keys:
            raise ValueError(f"Duplicate workbench topic key: {key}")
        keys.append(key)
        category = topic["category"]
        if not isinstance(category, str) or category not in category_labels:
            raise ValueError("Workbench topics require a reviewed business category")
        category_counts[category] += 1
        faq = _mapping(topic["faq"], "faq")[language]
        if not isinstance(faq, str) or not re.fullmatch(
            r"docs/[a-z0-9]+(?:-[a-z0-9]+)*(?:\.en)?\.md", faq
        ):
            raise ValueError("Workbench FAQ links must identify a root docs Markdown file")
        card_file = LANGUAGES[language]
        card_label = "阅读 7-Card" if language == "zh-CN" else "Read seven cards"
        faq_label = "阅读全文" if language == "zh-CN" else "Read the FAQ"
        articles.append(
            f"<article class='topic' data-round='{index}' data-category='{category}'>\n"
            f"<span class='tag'>ROUND {index} · {key.upper()}</span>\n"
            f"<h2>{_localized(topic['headline'], language, 'headline')}</h2>\n"
            f"<p>{_localized(topic['summary'], language, 'summary')}</p>\n"
            f"<a href='{key}/{card_file}'>{card_label}</a> · "
            f"<a href='../../{faq}'>{faq_label}</a>\n"
            "</article>\n"
        )
    title = ("商业智能体：选型与交易授权工作台" if language == "zh-CN"
             else "Commercial agents: selection and transaction authority")
    evidence = ("案例为 synthetic；商业 KPI 为 not_measured。卡片不是模型 benchmark。"
                "官方价格、合成预算与真实账单必须区分。" if language == "zh-CN"
                else "Cases are synthetic; commercial KPIs are not_measured. These are not model "
                "benchmarks. Distinguish official prices, synthetic budgets and actual bills.")
    boundary = ("模型提出方案；确定性服务核验权限、预算、报价、幂等与终态。"
                "工具可调用不等于生产交易获准。" if language == "zh-CN"
                else "Models propose; deterministic services verify authority, budget, quotes, "
                "idempotency and terminal states. Callable tools are not production approval.")
    peer = "index.en.html" if language == "zh-CN" else "index.html"
    suffix = "" if language == "zh-CN" else ".en"
    catalog = f"../../docs/research/{shift_date}-commercial-agent-selection-index{suffix}.md"
    all_label = "全部" if language == "zh-CN" else "All"
    filters = (
        "<fieldset class='filters'><legend>按业务场景筛选 / Filter by business scenario</legend>"
        "<input type='radio' name='topic-category' id='filter-all' checked>"
        f"<label for='filter-all'>{all_label} ({len(topics)})</label>"
    )
    filter_css = ""
    for category, labels in category_labels.items():
        label = labels[0] if language == "zh-CN" else labels[1]
        count = category_counts[category]
        disabled = " disabled" if count == 0 else ""
        filters += (
            f"<input type='radio' name='topic-category' id='filter-{category}'{disabled}>"
            f"<label for='filter-{category}'>{label} ({count})</label>"
        )
        filter_css += (
            f"main:has(#filter-{category}:checked) .topic:not([data-category='{category}'])"
            "{display:none}"
        )
    filters += "</fieldset>"
    return (
        f"<!doctype html>\n<html lang='{language}'>\n<head>\n<meta charset='utf-8'>\n"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>\n"
        "<meta http-equiv='Content-Security-Policy' content=\"default-src 'none'; "
        "style-src 'unsafe-inline'\">\n"
        f"<title>{title}</title>\n<style>\n"
        "*{box-sizing:border-box}body{margin:0;background:#F8FAFC;color:#0F172A;"
        "font:18px/1.6 'Segoe UI',Aptos,Calibri,sans-serif;overflow-wrap:anywhere}"
        "main{max-width:1000px;margin:40px auto;padding:24px}h1{font-size:36px}"
        ".topic,aside{background:white;border:1px solid #CBD5E1;border-radius:12px;"
        "padding:24px;margin:20px 0}a{color:#1D4ED8}"
        ".tag{font:14px Consolas,monospace;color:#334155;overflow-wrap:anywhere}h2{font-size:24px}"
        ".filters{min-inline-size:0;background:white;border:1px solid #CBD5E1;border-radius:12px;padding:16px}"
        ".filters label{display:inline-block;max-width:calc(100% - 36px);"
        "overflow-wrap:anywhere;margin:8px 16px 8px 4px}.filters legend{font-weight:700;max-width:100%}"
        ".filters input:focus-visible+label{outline:2px solid #1D4ED8;outline-offset:4px}"
        ".filter-fallback{display:none}"
        + filter_css
        + "@supports not selector(:has(*)){.filters{display:none}.filter-fallback{display:block}}"
        "\n</style>\n</head>\n<body>\n<main>\n"
        f"<h1>{title}</h1>\n<p>{shift_date} BJT · <a href='{peer}'>中文 / English</a> · "
        f"<a href='{catalog}'>FAQ catalog / 双语目录</a></p>\n"
        f"<aside><strong>Evidence / 证据口径</strong><p>{evidence}</p></aside>\n"
        + filters
        + "<p class='filter-fallback'>当前浏览器显示完整目录，筛选不可用。 "
        "This browser shows the complete catalog; filters are unavailable.</p>\n"
        + "".join(articles)
        + f"<aside><strong>Launch boundary / 上线边界</strong><p>{boundary}</p></aside>\n"
        "</main>\n</body>\n</html>\n"
    )


def main() -> None:
    """Read one report JSON and write its two local HTML outputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    payload = _mapping(json.loads(args.source.read_text(encoding="utf-8")), "report")
    rendered = {name: render_report(payload, language) for language, name in LANGUAGES.items()}
    for name, content in rendered.items():
        args.source.with_name(name).write_text(content, encoding="utf-8", newline="\n")
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.info("Rendered seven unmeasured architecture cards in both languages: %s", args.source)


if __name__ == "__main__":
    main()
