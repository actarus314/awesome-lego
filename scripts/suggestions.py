#!/usr/bin/env python3
"""What the monthly review does today with each open suggestion (standard library, `gh` for the fetch).

The rules are those of contributing.md ("How it is answered"); this script holds their calendar, so that no session has
to read a state back from comments in prose. Each answer of a review or of the maintainer ends with a hidden marker that
this script writes and reads:

    <!-- suggestion: state=missing deadline=2027-02-05 moves=0 -->

`state` is listed, accepted (with `pr=<n>`), declined or missing (with `deadline` and `moves`, the times the deadline was
moved after facts from the author: at most once). A comment without a marker is not an answer (the acknowledgement of
Intake, a word of the maintainer).

Usage:
  suggestions.py plan [--today YYYY-MM-DD]        one line of JSON per open suggestion: number, action, why
  suggestions.py marker STATE --answered YYYY-MM-DD [--wait-until YYYY-MM-DD] [--moves N] [--pr N]
                                                   the lines that end an answer: "Deadline: ..." and the marker

Actions: answer (first answer, or again), decide (accepted or declined, never missing), close (the answer closes it but
it is open; `completed` when its pull request was merged), skip (nothing to do today).
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build import REPO, in_letters  # noqa: E402
from intake import FORMS, kind  # noqa: E402

REVIEW_DAY = 5   # the monthly review runs on the 5th (MAINTENANCE.md, Scheduled runs; checked by the tests)
STATES = ("listed", "accepted", "declined", "missing")
MARKER = re.compile(r"<!-- suggestion: (?P<fields>[a-z0-9=\- ]+) -->")


def parse_marker(body):
    """The fields of the last marker of a comment, or None."""
    found = MARKER.findall(body or "")
    if not found:
        return None
    fields = dict(f.split("=", 1) for f in found[-1].split() if "=" in f)
    return fields if fields.get("state") in STATES else None


def reviews_after(day):
    """Review dates strictly after `day` (the review of that very day does not count), one per month."""
    y, m = day.year, day.month
    if day.day >= REVIEW_DAY:
        m += 1
    while True:
        if m > 12:
            y, m = y + 1, 1
        yield dt.date(y, m, REVIEW_DAY)
        m += 1


def deadline(answered, wait_until=None):
    """The second review after the answer; or, when the wait depends on a later date, the first review on or after it."""
    it = reviews_after(answered)
    next(it)
    second = next(it)
    if wait_until:
        first_after = next(r for r in reviews_after(wait_until - dt.timedelta(days=1)) if r >= wait_until)
        if first_after > second:
            return first_after
    return second


def marker(state, answered, wait_until=None, moves=0, pr=None):
    """The lines that end an answer of this state."""
    if state not in STATES:
        raise ValueError(state)
    if state == "missing":
        d = deadline(answered, wait_until)
        return f"Deadline: {in_letters(d.isoformat(), 'en')}\n<!-- suggestion: state=missing deadline={d.isoformat()} moves={moves} -->"
    if state == "accepted":
        if not pr:
            raise ValueError("accepted needs the number of its pull request")
        return f"<!-- suggestion: state=accepted pr={pr} -->"
    return f"<!-- suggestion: state={state} -->"


def _day(stamp):
    return dt.date.fromisoformat(stamp[:10])


def plan(issue, comments, events, pulls, today):
    """(action, why) for one open issue. `comments` and `events` oldest first; `pulls`: number -> {merged, state}."""
    if not kind(issue):
        return "skip", "not a suggestion"
    staff = {issue.get("repo_owner")} | {c["user"]["login"] for c in comments if c.get("author_association") in ("OWNER", "MEMBER", "COLLABORATOR")}
    answers = [(c, parse_marker(c.get("body"))) for c in comments if c["user"]["login"] in staff and c["user"].get("type") != "Bot"]
    answers = [(c, f) for c, f in answers if f]
    if not answers:
        return "answer", "no answer yet"
    last, f = answers[-1]
    at = last["created_at"]
    if any(e.get("event") == "reopened" and e["created_at"] > at for e in events):
        return "answer", "reopened after its last answer: a new suggestion"
    state = f["state"]
    if state in ("listed", "declined"):
        return "close", f"answered {state} but still open"
    if state == "accepted":
        p = pulls.get(int(f.get("pr", 0) or 0))
        if p is None:
            return "answer", "accepted, but its pull request cannot be found"
        if p.get("merged"):
            return "close", "accepted and merged, but still open (completed)"
        if p.get("state") == "closed":
            return "answer", "accepted, but its pull request was closed without being merged"
        return "skip", "accepted, its pull request is open"
    due = dt.date.fromisoformat(f["deadline"])
    if due <= today:
        return "decide", f"deadline {due.isoformat()} reached: accepted or declined with what is known"
    author = issue["user"]["login"]
    facts = [c for c in comments if c["user"]["login"] == author and c["created_at"] > at]
    if facts and int(f.get("moves", 0)) < 1:
        return "answer", f"facts from its author since {_day(at).isoformat()}: a new answer with a new deadline (moves=1)"
    if facts:
        return "skip", f"facts from its author, deadline already moved once: decided on {due.isoformat()}"
    return "skip", f"waits for its deadline, {due.isoformat()}"


def _gh(path):
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path], check=True, capture_output=True, text=True).stdout
    pages = json.loads(out)
    return [x for page in pages for x in page] if pages and isinstance(pages[0], list) else pages


def fetch(today):
    """One plan per open suggestion of the repository (network: `gh api`)."""
    owner = REPO.split("/")[0]
    for issue in _gh(f"repos/{REPO}/issues?state=open&per_page=100"):
        if issue.get("pull_request") or not kind(issue):
            continue
        n = issue["number"]
        issue["repo_owner"] = owner
        comments = _gh(f"repos/{REPO}/issues/{n}/comments?per_page=100")
        events = _gh(f"repos/{REPO}/issues/{n}/timeline?per_page=100")
        pulls = {}
        for c in comments:
            f = parse_marker(c.get("body"))
            if f and f.get("pr", "").isdigit():
                p = json.loads(subprocess.run(["gh", "api", f"repos/{REPO}/pulls/{f['pr']}"], check=True, capture_output=True, text=True).stdout)
                pulls[int(f["pr"])] = {"merged": bool(p.get("merged_at")), "state": p.get("state")}
        action, why = plan(issue, comments, events, pulls, today)
        yield {"number": n, "form": kind(issue), "label": FORMS[kind(issue)]["label"], "action": action, "why": why}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    m = sub.add_parser("marker")
    m.add_argument("state", choices=STATES)
    m.add_argument("--answered", type=dt.date.fromisoformat, required=True)
    m.add_argument("--wait-until", type=dt.date.fromisoformat)
    m.add_argument("--moves", type=int, default=0)
    m.add_argument("--pr", type=int)
    a = ap.parse_args(argv)
    if a.cmd == "marker":
        print(marker(a.state, a.answered, a.wait_until, a.moves, a.pr))
    else:
        for line in fetch(a.today):
            print(json.dumps(line, ensure_ascii=False))


if __name__ == "__main__":
    main()
