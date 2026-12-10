"""Capture REAL screenshots for the PDF report.

1. Runs demo_cli.py / mcp_client_demo.py / run_eval.py, captures stdout,
   renders each into a terminal-style PNG via headless Chromium.
2. Launches the real Streamlit app and screenshots it (home + after running
   the headline question through the UI).
Run:  python docs/capture_screenshots.py
"""
import subprocess, sys, time, html, os, signal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
PY = sys.executable


def run(cmd):
    print("RUN", " ".join(cmd))
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=180)
    out = (p.stdout or "") + (("\n" + p.stderr) if p.returncode else "")
    out = "\n".join(l for l in out.splitlines() if not l.startswith("Processing request"))
    return out.strip()


def terminal_png(text, png_name, title, command):
    from playwright.sync_api import sync_playwright
    body = html.escape(text)
    doc = f"""<!doctype html><html><head><meta charset='utf-8'><style>
    body{{margin:0;background:#111827;font-family:'SF Mono',Menlo,Consolas,monospace}}
    .win{{margin:24px;border-radius:10px;overflow:hidden;box-shadow:0 10px 40px #000}}
    .bar{{background:#1f2937;color:#e5e7eb;padding:10px 14px;font-size:13px}}
    .dot{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px}}
    pre{{margin:0;background:#0b1220;color:#d1fae5;padding:18px 20px;font-size:12.5px;line-height:1.45;white-space:pre-wrap;word-break:break-word}}
    .cmd{{color:#93c5fd}}
    </style></head><body><div class='win'><div class='bar'>
    <span class='dot' style='background:#f87171'></span><span class='dot' style='background:#fbbf24'></span><span class='dot' style='background:#34d399'></span>
    &nbsp;{html.escape(title)}</div><pre><span class='cmd'>$ {html.escape(command)}</span>\n\n{body}</pre></div></body></html>"""
    p = SHOTS / (png_name + ".html"); p.write_text(doc)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto(p.as_uri()); pg.wait_for_timeout(400)
        pg.screenshot(path=str(SHOTS / png_name), full_page=True)
        b.close()
    print("screenshot:", png_name)


def streamlit_shots():
    from playwright.sync_api import sync_playwright
    port = 8517
    proc = subprocess.Popen([PY, "-m", "streamlit", "run", "app/streamlit_app.py",
                             "--server.port", str(port), "--server.headless", "true"],
                            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        url = f"http://localhost:{port}"
        for _ in range(60):
            time.sleep(1)
            try:
                import urllib.request
                urllib.request.urlopen(url, timeout=2); break
            except Exception:
                continue
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 1400, "height": 1000})
            pg.goto(url); pg.wait_for_timeout(6000)
            pg.screenshot(path=str(SHOTS / "screenshot_4_streamlit_home.png"), full_page=True)
            print("screenshot: screenshot_4_streamlit_home.png")
            # interact: pick headline question via the selectbox is fiddly; fill textarea directly + click Run
            try:
                ta = pg.locator("textarea").first
                ta.fill("Which suppliers have exposure to the port strike given our current open POs and alternative-sourcing options?")
                pg.get_by_text("Run agent").first.click()
                pg.wait_for_timeout(7000)
                pg.screenshot(path=str(SHOTS / "screenshot_5_streamlit_result.png"), full_page=True)
                print("screenshot: screenshot_5_streamlit_result.png")
            except Exception as e:
                print("streamlit interaction failed (home shot still usable):", e)
            b.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    demo = run([PY, "scripts/demo_cli.py"])
    (SHOTS / "demo_cli_output.txt").write_text(demo)
    terminal_png(demo[:9500], "screenshot_1_cli_demo.png", "demo_cli.py — headline + both guardrail refusals", "python scripts/demo_cli.py")

    mcpout = run([PY, "scripts/mcp_client_demo.py"])
    (SHOTS / "mcp_output.txt").write_text(mcpout)
    terminal_png(mcpout[:5500], "screenshot_2_mcp_client.png", "mcp_client_demo.py — real MCP over stdio", "python scripts/mcp_client_demo.py")

    ev = run([PY, "scripts/run_eval.py"])
    (SHOTS / "eval_output.txt").write_text(ev)
    terminal_png(ev, "screenshot_3_eval.png", "run_eval.py — 10/10 ground-truth questions", "python scripts/run_eval.py")

    streamlit_shots()
    print("DONE ->", SHOTS)
