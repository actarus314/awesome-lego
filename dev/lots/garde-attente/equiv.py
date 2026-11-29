"""Étalon de correction du lot premier-ecran : la page finale (annuaire rempli, fiches détaillées lues, Observatoire) doit être identique avant et après,
pour des arrivées variées. Usage : python3 -I equiv.py <site avant> <site après>
Rend, par cas, « identique » ou les premiers écarts."""
import difflib, functools, http.server, socketserver, sys, threading
from playwright.sync_api import sync_playwright

H = http.server.SimpleHTTPRequestHandler
H.log_message = lambda *a: None


def serve(d):
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(H, directory=d))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_address[1]}/"


CASES = [("", "en-US"), ("", "en-GB"), ("fr/", "fr-FR"), ("fr/", "de-DE"), ("#q=castle", "en-US"), ("fr/#q=cobi", "fr-FR"), ("#cat=brands", "en-US"),
         ("fr/#cat=shops,clubs&crit=active", "fr-FR"), ("#entry=lego", "en-US"), ("fr/#entry=bluebrixx", "fr-FR"), ("#observatory", "en-US"),
         ("fr/#view=table", "fr-FR"), ("#q=LEGO", "en-US"), ("fr/#scope=official", "fr-FR")]
GRAB = """() => ({dir: document.getElementById('view-dir').innerHTML, obs: document.getElementById('view-obs').innerHTML, title: document.title,
 hash: location.hash, focus: (document.activeElement || {}).id || '', y: Math.round(scrollY), ready: document.documentElement.className})"""


def grab(b, base, path, loc, wide):
    c = b.new_context(locale=loc, viewport={"width": 1440, "height": 900} if wide else {"width": 390, "height": 844}, is_mobile=not wide, has_touch=not wide)
    pg = c.new_page()
    pg.goto(base + path, wait_until="load")
    pg.wait_for_timeout(1500)
    pg.evaluate("dispatchEvent(new Event('beforeprint'))")  # every card filled
    pg.wait_for_timeout(2500)  # details.json read at idle
    if "#observatory" not in path:
        pg.evaluate("document.getElementById('view-obs')")
    out = pg.evaluate(GRAB)
    c.close()
    return out


def main():
    a, b_ = serve(sys.argv[1]), serve(sys.argv[2])
    bad = 0
    with sync_playwright() as p:
        br = p.chromium.launch()
        for wide in (False, True):
            for path, loc in CASES:
                x, y = grab(br, a, path, loc, wide), grab(br, b_, path, loc, wide)
                diffs = [k for k in x if x[k] != y[k]]
                tag = f"{'1440' if wide else '390'} {path or '/'} {loc}"
                if not diffs:
                    print(f"identique  {tag}")
                    continue
                bad += 1
                print(f"ÉCART      {tag} : {diffs}")
                for k in diffs:
                    if k in ("dir", "obs"):
                        sx, sy = x[k].replace(">", ">\n").splitlines(), y[k].replace(">", ">\n").splitlines()
                        print("   " + "\n   ".join(list(difflib.unified_diff(sx, sy, lineterm="", n=0))[:12]))
                    else:
                        print(f"   {k}: {x[k]!r} → {y[k]!r}")
        br.close()
    print(f"{bad} cas en écart sur {2 * len(CASES)}")


main()
