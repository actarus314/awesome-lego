"""Étalon du lot garde-attente : les contrôles de l'attente (scripts/check_site.py --wait-only) passent sur le dépôt
et échouent, chacun avec son message, sur chaque défaut réintroduit un à un dans une copie.
Usage : python3 -I dev/lots/garde-attente/etalon.py   (depuis la racine du dépôt ; Playwright et Chromium installés)"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAUTS = [  # nom, fichier, texte du dépôt, texte du défaut ; les cinq premiers : cahier du lot, les autres en plus
    ("PEND=null retiré de update0", "site-src/app.js", "function update0(all){PEND=null;", "function update0(all){"),
    ("PEND=null retiré de show", "site-src/app.js", "function show(view,first){if(!first)PEND=null;", "function show(view,first){"),
    ("garde de PEND retirée de det", "site-src/app.js", "const p=PEND;update(false);PEND=p", "update(false)"),
    ("setURL retiré de l'attente d'openEntry", "site-src/app.js", "if(quiet)setURL('#entry='+id);", ""),
    ("pied de page caché jusqu'à ready seulement", "site-src/style.css", "html:not(.late) #top~footer", "html:not(.ready) footer"),
    ("recherche tapée oubliée à l'arrivée du bloc", "site-src/app.js", "if(q.value.trim())setQuery(q.value);", ""),
    ("ligne « tout » sans attente", "site-src/app.js", "if(!LATE&&(a.dataset.cat||a.dataset.crit)){PEND=()=>a.click();return}", ""),
]


def run(site, out):
    t = time.monotonic()
    p = subprocess.run([sys.executable, str(ROOT / "scripts/check_site.py"), "--wait-only", "--site", str(site), "--json", str(out)], capture_output=True, text=True)
    found = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    return p.returncode, found, time.monotonic() - t, p.stdout + p.stderr


tmp = Path(tempfile.mkdtemp())
ok = True
code, found, dt, log = run(ROOT / "site", tmp / "depot.json")
print(f"dépôt : code {code}, {dt:.1f} s, {sum(len(v) for v in found.values())} constat(s)")
ok &= code == 0
for nom, f, avant, apres in DEFAUTS:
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
    code, found, dt, log = run(copie / "site", tmp / "out.json")
    vus = [f"{x['where']} — {x['detail']}" for k, v in found.items() for x in v]
    print(f"{'✓' if code else '✗'} {nom} : code {code}, {dt:.1f} s")
    for v in vus:
        print("    ", v)
    ok &= code != 0 and bool(vus)
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(0 if ok else 1)
