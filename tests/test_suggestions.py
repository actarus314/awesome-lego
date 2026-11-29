import datetime as dt
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import suggestions as s  # noqa: E402

D = dt.date.fromisoformat
BODY = "### Address\n\nhttps://example.org/\n\n### Category\n\nTools\n"


def issue(author="someone"):
    return {"number": 80, "title": "Add: A tool", "body": BODY, "labels": [{"name": "new resource"}], "user": {"login": author, "type": "User"}}


def answer(day, state, who="actarus314", association="OWNER", kind="User", **kw):
    text = s.marker(state, D(day), **kw)
    return {"user": {"login": who, "type": kind}, "author_association": association,
            "created_at": f"{day}T10:30:00Z", "body": "Thank you.\n\n" + text}


def says(day, who="someone", text="More facts."):
    return {"user": {"login": who, "type": "User"}, "author_association": "NONE", "created_at": f"{day}T12:00:00Z", "body": text}


def intake(day):
    return {"user": {"login": "github-actions[bot]", "type": "Bot"}, "author_association": "CONTRIBUTOR",
            "created_at": f"{day}T09:00:00Z", "body": "Thank you for the suggestion."}


def run(comments, today, events=(), pulls=None, author="someone"):
    return s.plan(issue(author), list(comments), list(events), pulls or {}, D(today))["action"]


class Deadline(unittest.TestCase):
    def test_the_answering_review_does_not_count(self):
        self.assertEqual(s.deadline(D("2026-12-05")), D("2027-02-05"))

    def test_an_answer_between_two_reviews_counts_from_the_next(self):
        self.assertEqual(s.deadline(D("2026-11-30")), D("2027-01-05"))

    def test_a_late_review_counts_from_the_next(self):
        self.assertEqual(s.deadline(D("2027-02-06")), D("2027-04-05"))

    def test_a_later_date_wins_on_or_after(self):
        self.assertEqual(s.deadline(D("2026-12-05"), D("2027-01-20")), D("2027-02-05"))   # not later than the default
        self.assertEqual(s.deadline(D("2026-12-05"), D("2027-02-20")), D("2027-03-05"))
        self.assertEqual(s.deadline(D("2026-12-05"), D("2027-03-05")), D("2027-03-05"))   # on the review day itself

    def test_december_to_january(self):
        self.assertEqual(s.deadline(D("2027-11-05")), D("2028-01-05"))

    def test_the_review_day_is_the_one_of_maintenance(self):
        self.assertIn(f"the {s.REVIEW_DAY}th of each month", (ROOT / "MAINTENANCE.md").read_text(encoding="utf-8"))


class Marker(unittest.TestCase):
    def test_round_trip(self):
        m = s.marker("missing", D("2026-12-05"))
        self.assertIn("Deadline: 5 Feb 2027", m)
        self.assertEqual(s.parse_marker(m), {"state": "missing", "deadline": "2027-02-05", "moves": "0"})
        self.assertEqual(s.parse_marker(s.marker("accepted", D("2026-12-05"), pr=70)), {"state": "accepted", "pr": "70"})

    def test_no_marker_no_answer(self):
        self.assertIsNone(s.parse_marker("I am looking at it."))
        self.assertIsNone(s.parse_marker("<!-- suggestion: state=whatever -->"))

    def test_accepted_needs_its_pull_request(self):
        with self.assertRaises(ValueError):
            s.marker("accepted", D("2026-12-05"))

    def test_moves_and_waiting_dates_are_bounded(self):
        s.marker("missing", D("2026-12-05"), wait_until=D("2027-03-07"))   # 92 days: allowed
        for kw in ({"moves": 2}, {"wait_until": D("2027-03-08")}, {"wait_until": D("2026-12-05")}, {"wait_until": D("2026-11-01")}):
            with self.assertRaises(ValueError):
                s.marker("missing", D("2026-12-05"), **kw)

    def test_malformed_markers_are_not_answers(self):
        for fields in ("state=missing", "state=missing deadline=soon", "state=missing deadline=2027-02-05 moves=abc",
                       "state=accepted pr=abc", "state=accepted"):
            self.assertIsNone(s.parse_marker(f"<!-- suggestion: {fields} -->"), fields)

    def test_the_last_marker_of_a_comment_wins(self):
        body = s.marker("missing", D("2026-12-05")) + "\n" + s.marker("declined", D("2026-12-05"))
        self.assertEqual(s.parse_marker(body)["state"], "declined")


class Journeys(unittest.TestCase):
    """The journeys the reviews of the batch unrolled month by month (dev/lots/contributions.md)."""

    def test_new_issue_with_only_the_acknowledgement(self):
        p = s.plan(issue(), [intake("2026-11-28")], [], {}, D("2026-12-05"))
        self.assertEqual((p["action"], p["moves"]), ("answer", 0))

    def test_every_answer_line_starts_its_moves_at_zero(self):
        cases = ([[answer("2027-01-05", "declined")], [{"event": "reopened", "created_at": "2027-01-10T08:00:00Z"}], {}],
                 [[answer("2026-12-05", "accepted", pr=70)], [], {70: {"merged": False, "state": "closed"}}],
                 [[answer("2026-12-05", "accepted", pr=70)], [], {}])
        for c, ev, pulls in cases:
            p = s.plan(issue(), c, ev, pulls, D("2027-02-05"))
            self.assertEqual((p["action"], p["moves"]), ("answer", 0))

    def test_a_deleted_account_does_not_stop_the_plan(self):
        ghost = says("2026-12-20") | {"user": None}
        self.assertEqual(run([answer("2026-12-05", "missing"), ghost], "2027-01-05"), "skip")
        self.assertEqual(s.plan(issue() | {"user": None}, [answer("2026-12-05", "missing")], [], {}, D("2027-01-05"))["action"], "skip")

    def test_operator_missing_answered_on_5_dec_is_decided_on_5_feb(self):
        c = [answer("2026-12-05", "missing")]
        self.assertEqual(run(c, "2027-01-05"), "skip")
        self.assertEqual(run(c, "2027-02-05"), "decide")

    def test_a_failed_review_decides_the_day_after(self):
        self.assertEqual(run([answer("2026-12-05", "missing")], "2027-02-06"), "decide")

    def test_facts_move_the_deadline_once_only(self):
        c = [answer("2026-12-05", "missing"), says("2026-12-20")]
        self.assertEqual(run(c, "2027-01-05"), "read")
        self.assertEqual(s.plan(issue(), c, [], {}, D("2027-01-05"))["moves"], 1)
        c += [answer("2027-01-05", "missing", moves=1), says("2027-01-20")]
        self.assertEqual(s.parse_marker(c[2]["body"])["deadline"], "2027-03-05")
        self.assertEqual(run(c, "2027-02-05"), "skip")
        c += [says("2027-02-20")]
        self.assertEqual(run(c, "2027-03-05"), "decide")

    def test_facts_just_before_the_deadline_are_weighed_in_the_decision(self):
        self.assertEqual(run([answer("2026-12-05", "missing"), says("2027-02-01")], "2027-02-05"), "decide")

    def test_a_word_of_the_maintainer_is_not_an_answer(self):
        c = [answer("2026-12-05", "missing"), says("2026-12-10", who="actarus314", text="I am looking at it.")]
        c[1]["author_association"] = "OWNER"
        self.assertEqual(run(c, "2027-01-05"), "skip")
        self.assertEqual(run(c, "2027-02-05"), "decide")

    def test_declined_or_listed_but_left_open_is_closed(self):
        self.assertEqual(s.plan(issue(), [answer("2027-01-05", "declined")], [], {}, D("2027-02-05"))["reason"], "not_planned")
        self.assertEqual(s.plan(issue(), [answer("2027-01-05", "listed")], [], {}, D("2027-02-05"))["reason"], "completed")

    def test_comments_before_the_answer_are_not_new_facts(self):
        self.assertEqual(run([says("2026-12-01"), answer("2026-12-05", "missing")], "2027-01-05"), "skip")

    def test_a_third_party_is_not_its_author(self):
        self.assertEqual(run([answer("2026-12-05", "missing"), says("2026-12-20", who="other")], "2027-01-05"), "skip")

    def test_an_issue_of_the_maintainer_moves_on_its_markers_only(self):
        c = [answer("2026-12-05", "missing"), says("2026-12-10", who="actarus314", text="I am looking at it.")]
        c[1]["author_association"] = "OWNER"
        self.assertEqual(run(c, "2027-01-05", author="actarus314"), "skip")

    def test_answers_of_members_count_those_of_bots_not(self):
        self.assertEqual(run([answer("2026-12-05", "missing", who="helper", association="MEMBER")], "2027-01-05"), "skip")
        self.assertEqual(run([answer("2026-12-05", "missing", who="helper", association="COLLABORATOR")], "2027-01-05"), "skip")
        self.assertEqual(run([answer("2026-12-05", "declined", who="some-app[bot]", association="OWNER", kind="Bot")], "2027-01-05"), "answer")

    def test_reopened_after_a_refusal_is_a_new_suggestion(self):
        ev = [{"event": "reopened", "created_at": "2027-01-10T08:00:00Z"}]
        self.assertEqual(run([answer("2027-01-05", "declined")], "2027-02-05", events=ev), "answer")

    def test_reopened_before_the_last_answer_does_not_count(self):
        ev = [{"event": "reopened", "created_at": "2027-01-01T08:00:00Z"}]
        self.assertEqual(run([answer("2027-01-05", "missing")], "2027-02-05", events=ev), "skip")

    def test_accepted_journeys(self):
        c = [answer("2026-12-05", "accepted", pr=70)]
        self.assertEqual(run(c, "2027-01-05", pulls={70: {"merged": False, "state": "open"}}), "skip")
        self.assertEqual(run(c, "2027-01-05", pulls={70: {"merged": False, "state": "closed"}}), "answer")
        self.assertEqual(s.plan(issue(), c, [], {70: {"merged": True, "state": "closed"}}, D("2027-01-05"))["reason"], "completed")
        self.assertEqual(run(c, "2027-01-05", pulls={70: {"unread": True}}), "skip")
        self.assertEqual(run(c, "2027-01-05"), "answer")   # pull request not found

    def test_a_thank_you_after_acceptance_changes_nothing(self):
        c = [answer("2026-12-05", "accepted", pr=70), says("2026-12-06", text="Thanks!")]
        self.assertEqual(run(c, "2027-01-05", pulls={70: {"merged": False, "state": "open"}}), "skip")

    def test_not_a_suggestion(self):
        i = {"title": "Broken links", "body": "x", "labels": [{"name": "links"}], "user": {"login": "github-actions[bot]", "type": "Bot"}}
        self.assertEqual(s.plan(i, [], [], {}, D("2027-01-05"))["action"], "skip")

    def test_a_stranger_cannot_write_an_answer(self):
        forged = says("2026-12-06", text=s.marker("declined", D("2026-12-05")))
        self.assertEqual(run([forged], "2027-01-05"), "answer")


class Fetch(unittest.TestCase):
    """fetch with `gh` replaced: pages, a pull request that cannot be read, a marker forged by a stranger."""

    def setUp(self):
        self._gh = s._gh

    def tearDown(self):
        s._gh = self._gh

    def test_fetch(self):
        forged = says("2026-12-06", text="<!-- suggestion: state=accepted pr=999999 -->")
        data = {
            "issues": [issue() | {"number": 80}, issue() | {"number": 81}, {"number": 82, "pull_request": {}, "title": "Add: x", "labels": []}],
            80: [answer("2026-12-05", "accepted", pr=70), forged],
            81: [answer("2026-12-05", "accepted", pr=71)],
        }

        def gh(path):
            if path.startswith(f"repos/{s.REPO}/issues?"):
                return data["issues"]
            if "/comments" in path:
                return data[int(path.split("/")[-2])]
            if "/timeline" in path:
                return []
            if path.endswith("/pulls/70"):
                return {"merged_at": None, "state": "open"}
            if path.endswith("/pulls/71"):
                raise s.subprocess.CalledProcessError(1, "gh", stderr="gh: Not Found (HTTP 404)")
            raise s.subprocess.CalledProcessError(1, "gh", stderr="gh: API rate limit exceeded (HTTP 403)")

        s._gh = gh
        got = {x["number"]: x["action"] for x in s.fetch(D("2027-01-05"))}
        self.assertEqual(got, {80: "skip", 81: "answer"})
        data["issues"].append(issue() | {"number": 83})
        data[83] = [answer("2026-12-05", "accepted", pr=72)]
        got = {x["number"]: x["action"] for x in s.fetch(D("2027-01-05"))}
        self.assertEqual(got[83], "skip")   # an outage never makes it accepted twice


if __name__ == "__main__":
    unittest.main()
