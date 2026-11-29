"""La seconde d'attente du second bloc (#late), retenu 3 s par le serveur : gestes du visiteur pendant l'attente, état après son arrivée.
Usage : python3 -I attente.py <site>"""
import functools, http.server, socketserver, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(sys.argv[1])


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        p = Path(self.translate_path(self.path.split('?')[0].split('#')[0]))
        if p.is_dir(): p = p / "index.html"
        if not p.exists(): self.send_error(404); return
        if p.name == "details.json": time.sleep(1.5)
        b = p.read_bytes()
        self.send_response(200); self.send_header("Content-Type", self.guess_type(str(p))); self.send_header("Content-Length", str(len(b))); self.end_headers()
        i = b.find(b'<script id="late"')
        if i < 0 or p.name != "index.html":
            self.wfile.write(b); return
        self.wfile.write(b[:i]); self.wfile.flush(); time.sleep(3); self.wfile.write(b[i:])


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(H, directory=str(SITE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}/"
SHIFT = "window.__s=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__s+=e.value}).observe({type:'layout-shift',buffered:true});"
with sync_playwright() as p:
    b = p.chromium.launch()
    def ctx(w, h, mob=False):
        c = b.new_context(locale="en-US", viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob); c.add_init_script(SHIFT); return c, c.new_page()
    # A : clic sur une fiche de « Par où commencer », puis sur une puce de catégorie, pendant l'attente
    c, pg = ctx(1440, 900); pg.goto(base, wait_until="commit"); pg.wait_for_selector("html.ready", state="attached")
    pg.click("#journeys a[data-go]"); pg.wait_for_timeout(200)
    chip = pg.evaluate("(()=>{const b=document.querySelector('#f-cat [data-cat],#f-cat button');return b?(b.dataset.cat||b.textContent):''})()")
    pg.evaluate("document.querySelector('#f-cat [data-cat],#f-cat button').click()")
    pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(800)
    print("A  puce", chip, "→ adresse", pg.evaluate("location.hash"), "; compte", pg.evaluate("document.getElementById('count').textContent")); c.close()
    # B : clic sur une ligne « marque » à 390 px pendant l'attente
    c, pg = ctx(390, 844, True); pg.goto(base, wait_until="commit"); pg.wait_for_selector("html.ready", state="attached")
    pg.click("#journeys a[data-brand]")
    pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(1500)
    print("B  défilement", pg.evaluate("Math.round(scrollY)"), "; focus", pg.evaluate("(document.activeElement||{}).id"), "; adresse", pg.evaluate("location.hash")); c.close()
    # B2 : ligne « tout » d'une catégorie
    c, pg = ctx(390, 844, True); pg.goto(base, wait_until="commit"); pg.wait_for_selector("html.ready", state="attached")
    pg.click("#journeys li.all a[data-cat]")
    pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(1500)
    print("B2 défilement", pg.evaluate("Math.round(scrollY)"), "; adresse", pg.evaluate("location.hash")); c.close()
    # C : arrivée par #entry=
    c, pg = ctx(390, 844, True); pg.goto(base + "#entry=brickfall", wait_until="commit"); pg.wait_for_selector("html.ready", state="attached"); pg.wait_for_timeout(300)
    during = pg.evaluate("[location.hash, document.getElementById('langbtn').getAttribute('href')]")
    pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(1500)
    print("C  pendant", during, "; après", pg.evaluate("[location.hash, !!document.querySelector('#r-brickfall.focus')]")); c.close()
    # E : #q=COBI (mode marque), details.json arrivé pendant l'attente, clic sur une fiche avant
    c, pg = ctx(1440, 900); pg.goto(base + "#q=COBI", wait_until="commit"); pg.wait_for_selector("html.ready", state="attached")
    pg.click("#journeys a[data-go]"); pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(1500)
    print("E  adresse", pg.evaluate("location.hash"), "; fiche ouverte", pg.evaluate("!!document.querySelector('.card.focus')")); c.close()
    # F : clic sur une fiche puis sur l'onglet Observatoire pendant l'attente
    c, pg = ctx(1440, 900); pg.goto(base, wait_until="commit"); pg.wait_for_selector("html.ready", state="attached")
    pg.click("#journeys a[data-go]"); pg.click("a[data-view=obs]"); pg.wait_for_selector("html.late", state="attached"); pg.wait_for_timeout(1500)
    print("F  adresse", pg.evaluate("location.hash"), "; vue annuaire cachée", pg.evaluate("document.getElementById('view-dir').hidden")); c.close()
    # D : décalage de mise en page sur grands écrans en hauteur
    for w, h in ((1440, 2200), (3840, 2160), (1440, 3000), (390, 844)):
        c, pg = ctx(w, h, w < 700); pg.goto(base, wait_until="load"); pg.wait_for_timeout(2500)
        print(f"D  {w}x{h} décalage", round(pg.evaluate("window.__s"), 4)); c.close()
    b.close()
