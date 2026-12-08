"""Reproducible Playwright + Edge CDP + FFmpeg recorder for the 6 Retail Fusion Demo videos.

Produces 6 H.264 MP4 clips (1280x720, yuv420p, +faststart) and 6 PNG posters in:
  reports/retail-store-agent-fusion/media/
    - overview-story-animation.mp4 + overview-story-poster.png
    - clip-01-store-voice-3d.mp4   + clip-01-poster.png
    - clip-02-webiq-external.mp4   + clip-02-poster.png
    - clip-03-fabric-retailer.mp4  + clip-03-poster.png
    - clip-04-databricks-supplier.mp4 + clip-04-poster.png
    - clip-05-ap2-3way-verify.mp4  + clip-05-poster.png
"""

from __future__ import annotations

import functools
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

import playwright.sync_api as pw

REPO_ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = REPO_ROOT / "reports" / "retail-store-agent-fusion"
MEDIA_DIR = SITE_DIR / "media"
EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_browser_exe() -> str:
    for candidate in EDGE_CANDIDATES:
        if os.path.exists(candidate):
            return candidate
    raise FileNotFoundError("Could not find Microsoft Edge or Chrome executable.")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(directory))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def transcode_to_mp4(src_webm: Path, dst_mp4: Path) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src_webm),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "24",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-r",
        "24",
        "-vf",
        "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=#070B14",
        "-an",
        str(dst_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {dst_mp4.name}: {res.stderr[-600:]}")


def probe_mp4(mp4_path: Path) -> dict[str, object]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=codec_name,width,height,pix_fmt",
        "-show_entries",
        "format=duration,size",
        "-of",
        "json",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    stream = data["streams"][0]
    fmt = data["format"]
    return {
        "file": mp4_path.name,
        "codec": stream["codec_name"],
        "width": int(stream["width"]),
        "height": int(stream["height"]),
        "pix_fmt": stream["pix_fmt"],
        "duration_s": round(float(fmt["duration"]), 2),
        "size_kb": round(int(fmt["size"]) / 1024.0, 1),
    }


def focus_section(page: pw.Page, selector: str) -> None:
    page.evaluate(
        """(sel) => {
            const el = document.querySelector(sel);
            if (!el) return;
            const hdr = document.querySelector('.topbar');
            const offset = hdr ? Math.ceil(hdr.getBoundingClientRect().height) + 14 : 145;
            const y = el.getBoundingClientRect().top + window.scrollY - offset;
            window.scrollTo({ top: Math.max(0, y), behavior: 'instant' });
        }""",
        selector,
    )
    page.wait_for_timeout(350)


def inject_cursor_ripple(page: pw.Page) -> None:
    page.evaluate(
        """() => {
            if (document.getElementById('rec-pulse-style')) return;
            const st = document.createElement('style');
            st.id = 'rec-pulse-style';
            st.textContent = `
                .rec-highlight {
                    outline: 2px solid #38BDF8 !important;
                    outline-offset: 2px !important;
                    box-shadow: 0 0 20px rgba(56, 189, 248, 0.45) !important;
                    transition: all 0.25s ease !important;
                }
            `;
            document.head.appendChild(st);
        }"""
    )


def highlight_click(page: pw.Page, selector: str, pause_after_ms: int = 1600) -> None:
    page.evaluate(
        """(sel) => {
            document.querySelectorAll('.rec-highlight').forEach(n => n.classList.remove('rec-highlight'));
            const el = document.querySelector(sel);
            if (!el) return;
            const hdr = document.querySelector('.topbar');
            const minTop = hdr ? Math.ceil(hdr.getBoundingClientRect().height) + 12 : 145;
            const r = el.getBoundingClientRect();
            if (r.top < minTop || r.bottom > window.innerHeight - 16) {
                window.scrollTo({ top: Math.max(0, r.top + window.scrollY - minTop - 20), behavior: 'instant' });
            }
            el.classList.add('rec-highlight');
        }""",
        selector,
    )
    page.wait_for_timeout(300)
    page.locator(selector).click()
    page.wait_for_timeout(pause_after_ms)
    page.evaluate("() => document.querySelectorAll('.rec-highlight').forEach(n => n.classList.remove('rec-highlight'))")


def record_clip(
    browser: pw.Browser,
    url: str,
    clip_name: str,
    poster_name: str,
    script_fn,
    tmp_root: Path,
) -> dict[str, object]:
    clip_tmp = tmp_root / clip_name.replace(".mp4", "")
    clip_tmp.mkdir(parents=True, exist_ok=True)
    ctx = browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir=str(clip_tmp),
        record_video_size={"width": 1280, "height": 720},
    )
    page = ctx.new_page()
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(600)
    inject_cursor_ripple(page)

    poster_path = MEDIA_DIR / poster_name
    script_fn(page, poster_path)

    video = page.video
    ctx.close()
    raw_webm = Path(video.path())
    dst_mp4 = MEDIA_DIR / clip_name
    transcode_to_mp4(raw_webm, dst_mp4)
    return probe_mp4(dst_mp4)


def clip_overview(page: pw.Page, poster_path: Path) -> None:
    focus_section(page, "#hero-animation")
    page.locator("#anim-restart").click()
    page.wait_for_timeout(800)
    page.screenshot(path=str(poster_path))
    # Smoothly let all 5 steps play through (~24-25s total)
    for step in range(1, 6):
        page.locator(f'[data-anim-step="{step}"]').click()
        # Keep animation playing across each step's packet/truck motion
        page.wait_for_timeout(4800)


def clip_act1(page: pw.Page, poster_path: Path) -> None:
    focus_section(page, "#act-1")
    page.wait_for_timeout(700)
    page.screenshot(path=str(poster_path))
    highlight_click(page, '[data-scenario="normal"]', 1900)
    highlight_click(page, '[data-scenario="stale"]', 1900)
    highlight_click(page, '[data-scenario="no_stock"]', 1900)
    highlight_click(page, '[data-voice-tool="query_external_retail_signals"]', 1900)
    highlight_click(page, '[data-voice-tool="query_cross_org_inventory"]', 1900)
    highlight_click(page, '[data-voice-tool="draft_replenishment_proposal"]', 2400)


def clip_act2(page: pw.Page, poster_path: Path) -> None:
    focus_section(page, "#act-2")
    page.wait_for_timeout(900)
    page.screenshot(path=str(poster_path))
    page.wait_for_timeout(1400)
    # Trigger Food-Safety Recall AP2 Circuit Breaker ON
    highlight_click(page, "#toggle-recall", 3400)
    # Scroll slightly to show prompt-injection scrubbing box cleanly
    page.evaluate("() => window.scrollBy({ top: 150, behavior: 'smooth' })")
    page.wait_for_timeout(2400)
    page.evaluate("() => window.scrollBy({ top: -150, behavior: 'smooth' })")
    page.wait_for_timeout(800)
    # Clear recall back to normal
    highlight_click(page, "#toggle-recall", 2400)


def clip_act3(page: pw.Page, poster_path: Path) -> None:
    focus_section(page, "#act-3")
    page.wait_for_timeout(900)
    page.screenshot(path=str(poster_path))
    page.wait_for_timeout(2200)
    # Highlight 5-store matrix then KQL & OneLake Shortcut box
    page.evaluate(
        """() => {
            const p = document.querySelectorAll('#act-3 .panel');
            if (p[0]) p[0].classList.add('rec-highlight');
        }"""
    )
    page.wait_for_timeout(2800)
    page.evaluate(
        """() => {
            const p = document.querySelectorAll('#act-3 .panel');
            if (p[0]) p[0].classList.remove('rec-highlight');
            if (p[1]) p[1].classList.add('rec-highlight');
        }"""
    )
    page.wait_for_timeout(3200)
    page.evaluate("() => document.querySelectorAll('.rec-highlight').forEach(n => n.classList.remove('rec-highlight'))")
    page.wait_for_timeout(1800)


def clip_act4(page: pw.Page, poster_path: Path) -> None:
    focus_section(page, "#act-4")
    page.wait_for_timeout(900)
    page.screenshot(path=str(poster_path))
    page.wait_for_timeout(1800)
    # Switch to supplier_ops to show internal columns
    highlight_click(page, '[data-uc-role="supplier_ops"]', 3600)
    # Switch back to retailer_partner to prove dynamic masking & isolation
    highlight_click(page, '[data-uc-role="retailer_partner"]', 3200)
    # Highlight Genie panel
    page.evaluate(
        """() => {
            const p = document.querySelectorAll('#act-4 .panel');
            if (p[1]) p[1].classList.add('rec-highlight');
        }"""
    )
    page.wait_for_timeout(2600)
    page.evaluate("() => document.querySelectorAll('.rec-highlight').forEach(n => n.classList.remove('rec-highlight'))")


def clip_act5(page: pw.Page, poster_path: Path) -> None:
    focus_section(page, "#act-5")
    page.wait_for_timeout(900)
    page.screenshot(path=str(poster_path))
    page.wait_for_timeout(1400)
    # Fault 1: Invoice Overbill / Price Drift ON -> OFF
    highlight_click(page, "#toggle-overbill", 2800)
    highlight_click(page, "#toggle-overbill", 1500)
    # Fault 2: Wrong-Shelf Verification ON -> OFF
    highlight_click(page, "#toggle-wrong-shelf", 2800)
    highlight_click(page, "#toggle-wrong-shelf", 1600)
    # Scroll to Measured vs Modeled Outcomes
    page.evaluate("() => window.scrollBy({ top: 190, behavior: 'smooth' })")
    page.wait_for_timeout(2600)


def main() -> int:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    exe = find_browser_exe()
    server, port = start_static_server(SITE_DIR)
    url = f"http://127.0.0.1:{port}/index.html"

    cdp_port = 9244
    user_data_dir = tempfile.mkdtemp(prefix="edge_retail_rec_")
    video_tmp_dir = Path(tempfile.mkdtemp(prefix="retail_webm_"))
    proc = subprocess.Popen(
        [
            exe,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            f"--remote-debugging-port={cdp_port}",
            f"--user-data-dir={user_data_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        ready = False
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json/version", timeout=1) as r:
                    if r.status == 200:
                        ready = True
                        break
            except Exception:
                time.sleep(0.25)
        if not ready:
            raise RuntimeError("Headless Edge CDP did not become ready in time.")

        clips = [
            ("overview-story-animation.mp4", "overview-story-poster.png", clip_overview),
            ("clip-01-store-voice-3d.mp4", "clip-01-poster.png", clip_act1),
            ("clip-02-webiq-external.mp4", "clip-02-poster.png", clip_act2),
            ("clip-03-fabric-retailer.mp4", "clip-03-poster.png", clip_act3),
            ("clip-04-databricks-supplier.mp4", "clip-04-poster.png", clip_act4),
            ("clip-05-ap2-3way-verify.mp4", "clip-05-poster.png", clip_act5),
        ]

        only_filter = [a for a in sys.argv[1:] if not a.startswith("-")]
        if only_filter:
            clips = [c for c in clips if any(tok in c[0] for tok in only_filter)]

        results = []
        with pw.sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{cdp_port}")
            for mp4_name, poster_name, fn in clips:
                print(f"[REC] Recording {mp4_name} ...", flush=True)
                meta = record_clip(browser, url, mp4_name, poster_name, fn, video_tmp_dir)
                print(f"[OK ] {meta}", flush=True)
                results.append(meta)
            browser.close()

        print("\n=== RECORDING SUMMARY ===")
        print(json.dumps(results, indent=2))
        return 0
    finally:
        server.shutdown()
        server.server_close()
        try:
            proc.kill()
            proc.wait(timeout=5)
        except Exception:
            pass
        shutil.rmtree(video_tmp_dir, ignore_errors=True)
        shutil.rmtree(user_data_dir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
