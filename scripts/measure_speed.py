#!/usr/bin/env python3
"""Speed of the built website (site/) on a slow phone: the time until the first screen is complete, and until the directory's list is displayed.

What it takes for a change to be kept: MAINTENANCE.md, "The website" (the rule of speed, decision of 30 Nov 2026). Conditions: Chromium, processor slowed 4 times, slow 4G network (150 ms
round trip, 1.6 Mbit/s down, 750 kbit/s up), files compressed with gzip as GitHub Pages sends them, empty cache, a 390 px wide phone; each page loaded 5 times, the median
kept. Measured on every load:
- first screen: from the start of the navigation to the last change of the image of the screen (the browser's own screen capture, compared to the pixel), watched until
  2 seconds after the list; shift: the layout shifts of that time added up (layout-shift entries, 0 when nothing moves);
- list: from the start of the navigation to the first frame painted after the list holds its cards;
- longest task and total blocking time (the part of each task beyond 50 ms) until then;
- quiet: the longest task from the list to the first focus of the search field, 5 seconds later (what the page does
  while the visitor reads: the rest of the list, details.json, the search index);
- focus: the longest task in the 1.5 seconds after the search field takes the focus;
- search: the longest task in the 1.5 seconds after a word is typed into it (the first results).
The same page is also loaded at 1440 px (a laptop), for the first screen, the shift and the list only.
A task is seen from 50 ms (the browser reports no shorter one): a longest task of 0, printed "under 50 ms", means that none reached 50 ms.

Usage: python3 scripts/measure_speed.py [--site site] [--runs 5] [--json out.json] [--chrome /path/to/chrome] [--hash '#entry=<id>']
(--hash: the arrival by a link to the pages with this address, a shared link to one entry for instance)
Needs `pip install playwright` and `playwright install chromium` (or --chrome). Prints one line per page.
"""
import argparse
import functools
import gzip
import http.server
import json
import socketserver
import statistics
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUIET, WINDOW = 5000, 1500  # ms: from the list to the focus of the search field; then the time watched after the focus and after the word typed
WORD = "castle"  # the first search: a word of many entries

WATCH = """
window.__speed = {tasks: [], shift: 0};
new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__speed.shift += e.value }).observe({type: 'layout-shift', buffered: true});
new PerformanceObserver(l => { for (const e of l.getEntries()) window.__speed.tasks.push([e.startTime, e.duration]) }).observe({type: 'longtask', buffered: true});
const mo = new MutationObserver(() => {
  if (window.__speed.list) return;
  const list = document.getElementById('list');
  if (list && list.querySelector('.card')) {
    window.__speed.list = -1;
    requestAnimationFrame(() => requestAnimationFrame(() => { window.__speed.list = performance.now() }));
  }
});
mo.observe(document, {childList: true, subtree: true});  // from the first byte: the page's script fills the list before DOMContentLoaded
"""


SETTLE = 2000  # ms after the list during which the first screen is watched


def measure(browser, url, wide=False):
    c = browser.new_context(viewport={"width": 1440, "height": 900} if wide else {"width": 390, "height": 844}, is_mobile=not wide, has_touch=not wide,
                            device_scale_factor=1 if wide else 2, bypass_csp=True)  # the page's policy would refuse the measuring script
    c.add_init_script(WATCH)
    pg = c.new_page()
    cdp = c.new_cdp_session(pg)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6e6 / 8, "uploadThroughput": 750e3 / 8})
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    frames = []  # (time in seconds since 1970, image): the browser sends a frame each time the screen changes
    cdp.on("Page.screencastFrame", lambda f: (frames.append((f["metadata"]["timestamp"], f["data"])), cdp.send("Page.screencastFrameAck", {"sessionId": f["sessionId"]})))
    cdp.send("Page.enable")
    cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})
    pg.goto(url, wait_until="load", timeout=120000)
    pg.wait_for_function("window.__speed && window.__speed.list > 0", timeout=120000)
    pg.wait_for_timeout(SETTLE)
    cdp.send("Page.stopScreencast")
    origin, shift = pg.evaluate("[performance.timeOrigin, window.__speed.shift]")
    k = len(frames)
    while k > 1 and frames[k - 2][1] == frames[-1][1]:
        k -= 1  # back over the frames equal to the last one: the first of them is when the screen took its final image
    if not frames:
        raise RuntimeError("the browser sent no image of the screen: no first screen to measure")
    last = frames[k - 1][0]
    first = {"first": round(max(0, last * 1000 - origin)), "shift": round(shift, 3)}
    if wide:
        s = pg.evaluate("window.__speed")
        c.close()
        return {**first, "list": round(s["list"])}
    pg.wait_for_timeout(QUIET - SETTLE)
    focus = pg.evaluate("performance.now()")  # read before the task that gives the focus, which starts before its own first line
    pg.evaluate("document.getElementById('q').focus()")
    pg.wait_for_timeout(WINDOW)
    typed = pg.evaluate("performance.now()")
    pg.keyboard.type(WORD)
    pg.wait_for_timeout(WINDOW)
    s = pg.evaluate("window.__speed")
    c.close()
    longest = lambda a, b: round(max((d for t, d in s["tasks"] if a <= t < b), default=0))
    before = [(t, d) for t, d in s["tasks"] if t < s["list"]]
    return {**first, "list": round(s["list"]), "longest": round(max((d for _, d in before), default=0)), "blocking": round(sum(max(0, d - 50) for _, d in before)),
            "quiet": longest(s["list"], focus), "focus": longest(focus, typed), "search": longest(typed, float("inf"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "site"))
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--json", default="")
    ap.add_argument("--chrome", default="")
    ap.add_argument("--hash", default="", help="address part added to both pages, e.g. #entry=<id>")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright

    class Gzip(http.server.SimpleHTTPRequestHandler):
        """Compressed like GitHub Pages serves text files (gzip), so that the bytes on the wire are the real ones."""
        def log_message(self, *x):
            pass

        def do_GET(self):
            path = Path(self.translate_path(self.path))
            if path.is_dir():
                path = path / "index.html"
            if not path.is_file():
                return super().do_GET()
            body = path.read_bytes()
            kind = self.guess_type(str(path))
            zipped = "gzip" in self.headers.get("Accept-Encoding", "") and kind.split("/")[0] in ("text", "application") and not kind.endswith(("png", "woff2"))
            if zipped:
                body = gzip.compress(body, 6)
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            if zipped:
                self.send_header("Content-Encoding", "gzip")
            self.end_headers()
            self.wfile.write(body)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Gzip, directory=a.site))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": a.chrome} if a.chrome else {}), args=["--no-sandbox"])
        for name, path in (("en", ""), ("fr", "fr/")):
            runs = [measure(b, base + path + a.hash) for _ in range(a.runs)]
            med = {k: statistics.median(r[k] for r in runs) for k in runs[0]}
            wide = [measure(b, base + path + a.hash, wide=True) for _ in range(a.runs)]
            wmed = {k: statistics.median(r[k] for r in wide) for k in wide[0]}
            out[name] = {"median": med, "runs": runs, "wide": {"median": wmed, "runs": wide}}
            ms = lambda v: f"{v:.0f} ms" if v else "under 50 ms"
            print(f"{name}: first screen {med['first']:.0f} ms (shift {med['shift']:.3f}), list {med['list']:.0f} ms, longest task {ms(med['longest'])}, blocking {med['blocking']:.0f} ms; then longest task: quiet {ms(med['quiet'])}, "
                  f"focus {ms(med['focus'])}, search {ms(med['search'])}  (first screen of each run: {', '.join(str(r['first']) for r in runs)})")
            print(f"{name} at 1440 px: first screen {wmed['first']:.0f} ms (shift {wmed['shift']:.3f}), list {wmed['list']:.0f} ms  (first screen of each run: {', '.join(str(r['first']) for r in wide)})")
        b.close()
    srv.shutdown()
    worst = lambda k: max(out[n]["median"][k] for n in out)
    print(f"slower page: first screen {worst('first'):.0f} ms, list {worst('list'):.0f} ms; at 1440 px: first screen {max(out[n]['wide']['median']['first'] for n in out):.0f} ms")
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
