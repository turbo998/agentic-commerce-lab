"""Render a script-free bilingual commercial decision workbench from sealed scenarios."""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
from xml.etree import ElementTree

_DUFFEL_ASSET_SHA256: str = "927eb2959a7df22cfb02f4d8372ca5a6fdfacd1b7edb7afbc57d3ea5a884bfdd"


def _text(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Workbench text must be a nonempty string")
    return html.escape(value, quote=True)


def render_workbench(payload: dict[str, object], icon: bytes) -> str:
    """Render declared scenarios, preserving unknown metrics and official icon bytes."""
    product = payload.get("icon_product")
    duffel_asset = product == "Duffel Flights"
    if duffel_asset and hashlib.sha256(icon).hexdigest() != _DUFFEL_ASSET_SHA256:
        raise ValueError("Duffel Flights requires its unchanged official product asset")
    root = ElementTree.fromstring(icon)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("The official product asset must be an SVG")
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] in {"script", "foreignObject"}:
            raise ValueError("The product SVG must not contain executable or external content")
        if node.tag.rsplit("}", 1)[-1] == "image" and not duffel_asset:
            raise ValueError("Only the pinned official Duffel asset may contain its embedded bitmap")
        for key, value in node.attrib.items():
            local_duffel_reference = duffel_asset and value.startswith(("#", "data:image/png;base64,"))
            if key.lower().startswith("on") or (key.rsplit("}", 1)[-1] == "href" and not local_duffel_reference):
                raise ValueError("The product SVG must be self-contained")
    if payload["provenance"] != "synthetic" or payload["measurement_status"] != "not_measured":
        raise ValueError("Workbench scenarios are synthetic, not measured commercial outcomes")
    scenarios = payload["scenarios"]
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError("Workbench needs declared scenarios")
    inputs, panels, rules = [], [], []
    for number, item in enumerate(scenarios, 1):
        if not isinstance(item, dict):
            raise ValueError("Each scenario must be an object")
        checked = " checked" if number == 1 else ""
        inputs.append(f"<input type='radio' name='scenario' id='s{number}'{checked}>"
                      f"<label for='s{number}'>{_text(item['label'])}</label>")
        panels.append(f"<article class='scenario' id='p{number}'><h2>{_text(item['label'])}</h2>"
                      f"<p>{_text(item['input'])}</p><strong>{_text(item['decision'])}</strong>"
                      f"<p>{_text(item['reason'])}</p></article>")
        rules.append(f"main:has(#s{number}:checked) #p{number}{{display:block}}")
    icon_markup = ""
    icon_notice = "No vendor icon displayed on this page. No endorsement."
    if "icon_product" in payload:
        if product not in {"Microsoft Dynamics 365 Supply Chain Management", "Duffel Flights"}:
            raise ValueError("The asset must represent a supported, explicitly named product")
        icon_data = base64.b64encode(icon).decode("ascii")
        if duffel_asset:
            icon_markup = (
                f"<div class='product'><img src='data:image/svg+xml;base64,{icon_data}' "
                "alt='Duffel Flights'><small>Reference integration / 参考集成<br>Duffel Flights</small></div>"
            )
            icon_notice = (
                "Product asset: Duffel, unchanged official SVG; reference identification only. "
                "Rights retained by its owner. No endorsement. "
                "<a href='https://duffel.com/pricing'>Official source</a>"
            )
        else:
            icon_markup = (
                f"<div class='product'><img src='data:image/svg+xml;base64,{icon_data}' "
                "alt='Dynamics 365 Supply Chain Management'>"
                "<small>Reference integration / 参考集成<br>"
                "Microsoft Dynamics 365<br>Supply Chain Management</small></div>"
            )
            icon_notice = (
                "Product icon: Microsoft, unchanged official SVG; architecture/training use only. "
                "No endorsement. <a href='https://learn.microsoft.com/dynamics365/get-started/icons'>"
                "Official source and terms</a>"
            )
    return (
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<meta http-equiv='Content-Security-Policy' content=\"default-src 'none'; "
        "style-src 'unsafe-inline'; img-src data:\">"
        f"<title>{_text(payload['title'])}</title><style>"
        ":root{--bg:#f7f4ef;--surface:#fff;--text:#242424;--muted:#5c5c5c;"
        "--border:#dedede;--accent:#b11f4b}*{box-sizing:border-box}body{margin:0;"
        "background:var(--bg);color:var(--text);overflow-wrap:anywhere;"
        "font:18px/1.65 'Segoe UI',Aptos,Calibri,sans-serif}"
        "main{max-width:980px;margin:auto;padding:32px}header,.scenario,aside,fieldset{"
        "background:var(--surface);border:1px solid var(--border);border-radius:16px;"
        "padding:24px;margin:20px 0}h1{font-size:32px}a{color:var(--accent)}"
        ".product{display:flex;align-items:center;gap:12px;margin-bottom:16px}"
        "img{width:64px;height:64px;object-fit:contain}"
        "fieldset{min-inline-size:0}legend{max-width:100%}"
        "label{display:inline-block;max-width:calc(100% - 32px);padding:10px}input:focus-visible+label{"
        "outline:2px solid var(--accent)}.scenario{display:none}strong{color:var(--accent)}"
        ".fallback{display:none}footer{color:var(--muted);font-size:15px}"
        + "".join(rules)
        + "@supports not selector(:has(*)){fieldset{display:none}.scenario,.fallback{display:block}}"
        "</style></head><body><main><header>"
        + icon_markup +
        f"<h1>{_text(payload['title'])}</h1><p>{_text(payload['finding'])}</p>"
        "<p>SYNTHETIC · not_measured · No production API or payment executed.</p>"
        "<a href='index.html'>中文七卡</a> · <a href='index.en.html'>English cards</a>"
        "</header><fieldset><legend>切换商业场景 / Select a declared scenario</legend>"
        + "".join(inputs) + "</fieldset><p class='fallback'>筛选不可用，显示全部。 "
        "Filtering unavailable; all scenarios are shown.</p>"
        + "".join(panels)
        + "<aside><h2>商业上线边界 / Launch boundary</h2>"
        f"<p>{_text(payload['boundary'])}</p></aside><footer>"
        + icon_notice + "</footer></main></body></html>\n"
    )


def main() -> None:
    """Render one sealed workbench beside its report without contacting providers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--icon", required=True, type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    content = render_workbench(report["workbench"], args.icon.read_bytes())
    args.report.with_name("workbench.html").write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
