"""Étalon du lot garde-attente : les contrôles de l'attente (scripts/check_site.py --wait-only) passent sur le dépôt
et échouent sur chaque défaut réintroduit un à un dans une copie, dans le cas attendu et par un constat sur ce que fait la page
(un « sees nothing » ou un « stopped » ne compte pas).
Usage : python3 -I dev/lots/garde-attente/etalon.py   (depuis la racine du dépôt ; Playwright et Chromium installés ;
site/ reconstruit d'abord par scripts/build.py --site-only)"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from check_site import SEES_NOTHING  # noqa: E402 (ce qu'un cas dit quand il n'a pas pu jouer : un tel constat ne compte pas)
DEFAUTS = [  # nom, fichier, texte du dépôt, texte du défaut, cas attendu ; les cinq premiers : cahier du lot, les autres en plus
    ("PEND=null retiré de update0", "site-src/app.js", "function update0(all){PEND=null;", "function update0(all){", "a filter after an entry"),
    ("PEND=null retiré de show", "site-src/app.js", "function show(view,first){if(!first)PEND=null;", "function show(view,first){", "a view after an entry"),
    ("garde de PEND retirée de det", "site-src/app.js", "keepView(()=>update(false));PEND=p;", "keepView(()=>update(false));", "an entry in brand mode"),
    ("setURL retiré de l'attente d'openEntry", "site-src/app.js", "if(quiet)setURL('#entry='+id);", "", "a link to an entry"),
    ("pied de page caché jusqu'à ready seulement", "site-src/style.css", "html:not(.late) #top~footer", "html:not(.ready) footer", "no layout shift 1440×2200"),
    ("recherche tapée oubliée à l'arrivée du bloc", "site-src/app.js", "if(q.value.trim())setQuery(q.value);", "", "a search typed"),
    ("ligne « tout » sans attente", "site-src/app.js", "if(!LATE&&(a.dataset.cat||a.dataset.crit)){PEND=()=>a.click();return}", "", "a category line"),
    ("place gardée non rendue à l'arrivée du bloc", "site-src/app.js", "if(p)p();placeBack();", "if(p)p();", "a change of language"),
]


def run(site, out):
    t = time.monotonic()
    p = subprocess.run([sys.executable, str(ROOT / "scripts/check_site.py"), "--wait-only", "--site", str(site), "--json", str(out)], capture_output=True, text=True)
    found = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    return p.returncode, [(x["where"], x["detail"]) for v in found.values() for x in v], time.monotonic() - t


subprocess.run([sys.executable, str(ROOT / "scripts/build.py"), "--site-only"], check=True, capture_output=True)
tmp = Path(tempfile.mkdtemp())
ok = True
try:
    code, vus, dt = run(ROOT / "site", tmp / "depot.json")
    print(f"{'✓' if code == 0 and not vus else '✗'} dépôt : code {code}, {dt:.1f} s, {len(vus)} constat(s)")
    for w, d in vus:
        print("    ", w, "—", d)
    ok &= code == 0 and not vus
    for nom, f, avant, apres, cas in DEFAUTS:
        copie = tmp / "copie"
        shutil.rmtree(copie, ignore_errors=True)
        shutil.copytree(ROOT, copie, ignore=shutil.ignore_patterns(".git", "node_modules", "site"))
        src = (copie / f).read_text(encoding="utf-8")
        if src.count(avant) != 1:
            print(f"✗ {nom} : texte introuvable une seule fois dans {f}")
            ok = False
            continue
        (copie / f).write_text(src.replace(avant, apres), encoding="utf-8")
        subprocess.run([sys.executable, str(copie / "scripts/build.py"), "--site-only"], check=True, capture_output=True)
        (tmp / "out.json").unlink(missing_ok=True)
        code, vus, dt = run(copie / "site", tmp / "out.json")
        vu = code != 0 and any(w == cas and not any(r in d for r in SEES_NOTHING) for w, d in vus)
        print(f"{'✓' if vu else '✗'} {nom} : code {code}, {dt:.1f} s, attendu dans « {cas} »")
        for w, d in vus:
            print("    ", w, "—", d)
        ok &= vu
finally:
    shutil.rmtree(tmp, ignore_errors=True)
sys.exit(0 if ok else 1)
