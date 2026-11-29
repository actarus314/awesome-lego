"""Étalon du lot focus-marque (AL-94) : les cas « details.json arriving later » de scripts/check_site.py passent sur le dépôt
et échouent sur chaque morceau de la correction retiré un à un dans une copie, dans le cas attendu et par le constat attendu
(un « sees nothing » ou un « stopped » ne compte pas).
Usage : python3 -I dev/lots/focus-marque/etalon.py   (depuis la racine du dépôt ; Playwright et Chromium installés)"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from check_site import SEES_NOTHING  # noqa: E402
DET = "const p=PEND;if(ms){ms=null;if(st.q.trim()){setQuery(st.q);keepView(()=>update(false))}}else if(BM)keepView(()=>update(false));PEND=p;"
DEFAUTS = [  # nom, texte du dépôt, texte du défaut, cas attendu, mot du constat attendu
    ("redessin sans keepView (main avant le lot)", DET, "if(ms){ms=null;if(st.q.trim()){setQuery(st.q);update(false)}}else if(BM){const p=PEND;update(false);PEND=p}",
     "details.json after a brand line", "focus on"),
    ("focus non rendu", "if(n&&n.tagName===fTag&&document.activeElement!==n)n.focus({preventScroll:true})", "", "details.json on a card in brand mode", "focus on"),
    ("carte dépliée non rouverte", "if(d)d.open=true});  // filled by fillD", "});  // filled by fillD", "details.json on a card in brand mode", "folded"),
    ("place non tenue", "if(s)holdAt(s,top)}", "}", "details.json on a card in brand mode", "moved from"),
    ("place non tenue, en recherche", "if(s)holdAt(s,top)}", "}", "details.json during a search", "moved from"),
    ("lignes du tableau sans clé", "UNITS='article.card[id],tr[data-go],", "UNITS='article.card[id],", "details.json in the table", "focus on"),
    ("tenue sans arrêt (élément retiré, clic)", "if(HOLD!==h||!el.isConnected||", "if(HOLD!==h||", "details.json on a card in brand mode", "scrolls after a click"),
]


def run(site, out):
    p = subprocess.run([sys.executable, str(ROOT / "scripts/check_site.py"), "--wait-only", "--site", str(site), "--json", str(out)], capture_output=True, text=True)
    found = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    return p.returncode, [(x["where"], x["detail"]) for v in found.values() for x in v]


subprocess.run([sys.executable, str(ROOT / "scripts/build.py"), "--site-only"], check=True, capture_output=True)
tmp = Path(tempfile.mkdtemp())
ok = True
try:
    code, vus = run(ROOT / "site", tmp / "depot.json")
    print(f"{'✓' if code == 0 and not vus else '✗'} dépôt : code {code}, {len(vus)} constat(s)")
    ok &= code == 0 and not vus
    for nom, avant, apres, cas, mot in DEFAUTS:
        copie = tmp / "copie"
        shutil.rmtree(copie, ignore_errors=True)
        shutil.copytree(ROOT, copie, ignore=shutil.ignore_patterns(".git", "node_modules", "site"))
        f = copie / "site-src/app.js"
        src = f.read_text(encoding="utf-8")
        if src.count(avant) != 1:
            print(f"✗ {nom} : texte introuvable une seule fois dans site-src/app.js")
            ok = False
            continue
        f.write_text(src.replace(avant, apres), encoding="utf-8")
        subprocess.run([sys.executable, str(copie / "scripts/build.py"), "--site-only"], check=True, capture_output=True)
        (tmp / "out.json").unlink(missing_ok=True)
        code, vus = run(copie / "site", tmp / "out.json")
        vu = code != 0 and any(w == cas and mot in d and not any(r in d for r in SEES_NOTHING) for w, d in vus)
        print(f"{'✓' if vu else '✗'} {nom} : code {code}, attendu « {mot} » dans « {cas} »")
        for w, d in vus:
            print("    ", w, "—", d)
        ok &= vu
finally:
    shutil.rmtree(tmp, ignore_errors=True)
sys.exit(0 if ok else 1)
