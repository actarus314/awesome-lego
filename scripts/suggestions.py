#!/usr/bin/env python3
"""What the monthly review does today with each open suggestion (standard library, `gh` for the fetch).

The rules are those of contributing.md ("How it is answered"); this script holds their calendar, so that no session has
to read a state back from comments in prose. Each answer of a review or of the maintainer ends with a hidden marker that
this script writes and reads:

    <!-- suggestion: state=missing deadline=2027-02-05 moves=0 -->

`state` is listed, accepted (with `pr=<n>`), declined or missing (with `deadline` and `moves`, the times the deadline was
moved after facts from the author: at most once). Only a comment of the maintainer's account (OWNER, MEMBER or
COLLABORATOR, not a bot: the review posts as the maintainer, checked on 29 Nov 2026) can be an answer; a comment without a
valid marker is not one (the acknowledgement of Intake, a word of the maintainer, a marker forged by a stranger).

Usage:
  suggestions.py plan [--today YYYY-MM-DD]        one line of JSON per open suggestion: number, action, why, and for an
                                                   answer the options of its marker (`moves`); today: Paris time
  suggestions.py marker STATE --answered YYYY-MM-DD [--wait-until YYYY-MM-DD] [--moves N] [--pr N]
                                                   the lines that end an answer: "Deadline: ..." and the marker

Actions: answer (first answer, or again), read (comments of its author since the last answer: facts get an answer with
`--moves 1`, anything else nothing), decide (accepted or declined, never missing), close (the answer closes it but it is
open; `reason` gives the state_reason), skip (nothing to do today).
"""
import argparse
import datetime as dt
import zoneinfo
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build import REPO, in_letters  # noqa: E402
from intake import FORMS, STAFF, kind  # noqa: E402

REVIEW_DAY = 5   # the monthly review runs on the 5th (MAINTENANCE.md, Scheduled runs; checked by the tests)
STATES = ("listed", "accepted", "declined", "missing")
MARKER = re.compile(r"<!-- suggestion: (?P<fields>[a-z0-9=\- ]+) -->")


def parse_marker(body):
    """The fields of the last marker of a comment, checked; None when there is none or it is malformed."""
    found = MARKER.findall(body or "")
    if not found:
        return None
    fields = dict(f.split("=", 1) for f in found[-1].split() if "=" in f)
    state = fields.get("state")
    if state == "missing":
        try:
            dt.date.fromisoformat(fields.get("deadline", ""))
        except ValueError:
            return None
        return fields if fields.get("moves", "0") in ("0", "1") else None
    if state == "accepted":
        return fields if fields.get("pr", "").isdigit() else None
    return fields if state in ("listed", "declined") else None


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
    if moves not in (0, 1):
        raise ValueError("a deadline moves once at most")
    if wait_until and not answered < wait_until <= answered + dt.timedelta(days=92):
        raise ValueError("--wait-until: the day a resource reaches three months online, after the answer and within three months")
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


def is_answer(c):
    """A comment of the maintainer's account, not a bot, with a valid marker."""
    return c.get("author_association") in STAFF and (c.get("user") or {}).get("type") != "Bot" and parse_marker(c.get("body")) is not None


def plan(issue, comments, events, pulls, today):
    """{action, why[, reason, moves]} for one open issue. `comments` and `events` oldest first; `pulls`: number -> {merged,
    state}, a pull request that could not be read being absent."""
    if not kind(issue):
        return {"action": "skip", "why": "not a suggestion"}
    answers = [c for c in comments if is_answer(c)]
    if not answers:
        return {"action": "answer", "why": "no answer yet", "moves": 0}
    last = answers[-1]
    f, at = parse_marker(last["body"]), last["created_at"]
    if any(e.get("event") == "reopened" and (e.get("created_at") or "") > at for e in events):
        return {"action": "answer", "why": "reopened after its last answer: a new suggestion", "moves": 0}
    state = f["state"]
    if state in ("listed", "declined"):
        return {"action": "close", "why": f"answered {state} but still open", "reason": "completed" if state == "listed" else "not_planned"}
    if state == "accepted":
        p = pulls.get(int(f["pr"]))
        if p is None:
            return {"action": "answer", "why": f"accepted, but pull request #{f['pr']} does not exist", "moves": 0}
        if p.get("unread"):
            return {"action": "skip", "why": f"accepted, pull request #{f['pr']} could not be read today: next review"}
        if p.get("merged"):
            return {"action": "close", "why": "accepted and merged, but still open", "reason": "completed"}
        if p.get("state") == "closed":
            return {"action": "answer", "why": "accepted, but its pull request was closed without being merged", "moves": 0}
        return {"action": "skip", "why": "accepted, its pull request is open"}
    due = dt.date.fromisoformat(f["deadline"])
    if due <= today:
        return {"action": "decide", "why": f"deadline {due.isoformat()} reached: accepted or declined with what is known"}
    author = (issue.get("user") or {}).get("login")
    said = [c for c in comments if author and (c.get("user") or {}).get("login") == author and c.get("author_association") not in STAFF and c["created_at"] > at]
    if said and f.get("moves", "0") == "0":
        return {"action": "read", "why": f"{len(said)} comment(s) of its author since {_day(at).isoformat()}: facts get a new answer", "moves": 1}
    if said:
        return {"action": "skip", "why": f"comments of its author, deadline already moved once: decided on {due.isoformat()}"}
    return {"action": "skip", "why": f"waits for its deadline, {due.isoformat()}"}


def _gh(path):
    """One object, or every item of a paginated list (`--slurp` gives a list of pages)."""
    if "?" not in path:
        return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path], check=True, capture_output=True, text=True).stdout
    return [x for page in json.loads(out) for x in page]


def fetch(today):
    """One plan per open suggestion of the repository (network: `gh api`)."""
    for issue in _gh(f"repos/{REPO}/issues?state=open&per_page=100"):
        if issue.get("pull_request") or not kind(issue):
            continue
        n = issue["number"]
        comments = _gh(f"repos/{REPO}/issues/{n}/comments?per_page=100")
        events = _gh(f"repos/{REPO}/issues/{n}/timeline?per_page=100")
        pulls = {}
        for c in comments:
            if is_answer(c) and parse_marker(c["body"])["state"] == "accepted":
                pr = int(parse_marker(c["body"])["pr"])
                try:
                    p = _gh(f"repos/{REPO}/pulls/{pr}")
                except subprocess.CalledProcessError as e:
                    if "404" not in (e.stderr or ""):
                        pulls[pr] = {"unread": True}   # an outage or a rate limit: wait, never accept twice
                    continue   # no such pull request: the issue is answered again
                except ValueError:
                    pulls[pr] = {"unread": True}
                    continue
                pulls[pr] = {"merged": bool(p.get("merged_at")), "state": p.get("state")}
        yield {"number": n, "form": kind(issue), "label": FORMS[kind(issue)]["label"], **plan(issue, comments, events, pulls, today)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--today", type=dt.date.fromisoformat, help="default: today in Paris")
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
        try:
            today = a.today or dt.datetime.now(zoneinfo.ZoneInfo("Europe/Paris")).date()
        except zoneinfo.ZoneInfoNotFoundError:
            today = dt.datetime.now(dt.timezone.utc).date()   # the same day at 10:13 in Paris, when the review runs
        for line in fetch(today):
            print(json.dumps(line, ensure_ascii=False))


if __name__ == "__main__":
    main()
