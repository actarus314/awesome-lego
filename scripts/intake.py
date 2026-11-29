#!/usr/bin/env python3
"""First answer to an issue opened from a form (standard library only).

Reads the event of an opened issue (GITHUB_EVENT_PATH) and writes, in the folder given:
- label.txt: the label of the form when the issue is missing it ("new resource" or "correction"), else nothing;
- comment.md: one acknowledgement saying when and how the suggestion is answered, else nothing.

The issue is recognised by its label, else by the title of its form ("Add:" or "Fix:") together with the headings of
that form; anything else is left alone. The text of the issue is never copied into the outputs: label and comment are
fixed texts, so that nothing a stranger writes reaches a command or the comment. No comment for an issue opened by a bot
or by someone with write access to the repository (they handle it themselves).

Usage: intake.py EVENT_JSON OUT_DIR
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build import PAGES, REPO  # noqa: E402  (the one place of each address)

RULES = f"{PAGES}about/#selection"
SCHEDULE = f"https://github.com/{REPO}/blob/main/MAINTENANCE.md#scheduled-runs"
STAFF = {"OWNER", "MEMBER", "COLLABORATOR"}

FORMS = {
    "add": {
        "label": "new resource",
        "title": re.compile(r"\s*add\s*:", re.I),
        "headings": ("### Address", "### Category"),
        "comment": (
            "Thank you for the suggestion. It is read at its source during the next monthly review ([schedule]({schedule})), "
            "against [what gets in and what stays out]({rules}), with who runs it, whether it works as described, how long "
            "it has been online and what the directory already lists. If it gets in, the pull request that adds it closes this issue when it is merged; "
            "if not, the reason is written here and the issue is closed; if something is missing to decide, the comment "
            "says what. Facts or sources can be added in a comment until then."
        ),
    },
    "fix": {
        "label": "correction",
        "title": re.compile(r"\s*fix\s*:", re.I),
        "headings": ("### Entry name", "### What is wrong, and the correct information"),
        "comment": (
            "Thank you for the report. It is checked at the source during the next monthly review ([schedule]({schedule})). "
            "The pull request that corrects the entry closes this issue when it is merged; if the entry stays as it is, the "
            "reason is written here and the issue is closed; if something is missing to decide, the comment says what. "
            "A source can be added in a comment until then."
        ),
    },
}


def kind(issue):
    """Which form the issue comes from: "add", "fix" or None."""
    labels = {(l.get("name") or "") for l in issue.get("labels") or []}
    for k, f in FORMS.items():
        if f["label"] in labels:
            return k
    title, body = issue.get("title") or "", issue.get("body") or ""
    for k, f in FORMS.items():
        if f["title"].match(title) and all(h in body for h in f["headings"]):
            return k
    return None


def plan(event):
    """(label to add or "", comment or "") for an "opened" event."""
    issue = event.get("issue") or {}
    if event.get("action") != "opened" or issue.get("pull_request"):
        return "", ""
    k = kind(issue)
    if not k:
        return "", ""
    f = FORMS[k]
    labels = {(l.get("name") or "") for l in issue.get("labels") or []}
    label = "" if f["label"] in labels else f["label"]
    user = issue.get("user") or {}
    if user.get("type") == "Bot" or issue.get("author_association") in STAFF:
        return label, ""
    return label, f["comment"].format(schedule=SCHEDULE, rules=RULES) + "\n"


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__)
    event = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    out = pathlib.Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    label, comment = plan(event)
    (out / "label.txt").write_text(label, encoding="utf-8")
    (out / "comment.md").write_text(comment, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv)
