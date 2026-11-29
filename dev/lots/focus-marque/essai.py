"""Reproduction du 29/11 (lot focus-marque, AL-94) : mode marque ouvert, puis details.json relâché ; le focus avant et après.
Usage : python3 -I dev/lots/focus-marque/essai.py site"""
import functools, http.server, socketserver, sys, threading
from playwright.sync_api import sync_playwright
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(type("Q",(http.server.SimpleHTTPRequestHandler,),{"log_message":lambda *a:None}), directory=sys.argv[1]))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}/"
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True, reduced_motion="reduce"); pg = c.new_page()
    parked = []; pg.route("**/details.json", lambda r: parked.append(r))
    pg.goto(base); pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(300)
    pg.click("#journeys a[data-brand]"); pg.wait_for_timeout(300)
    print("avant details.json :", pg.evaluate("(document.activeElement||{}).id"), "; demandé :", bool(parked))
    for _ in range(100):
        if parked: break
        pg.wait_for_timeout(50)
    parked[0].continue_(); pg.wait_for_timeout(800)
    print("après details.json :", pg.evaluate("(document.activeElement||{}).id") or "(body)")
