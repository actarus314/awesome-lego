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
    return {"title": "Add: A tool", "body": BODY, "labels": [{"name": "new resource"}],
            "user": {"login": author, "type": "User"}, "repo_owner": "actarus314"}


def answer(day, state, **kw):
    text = s.marker(state, D(day), **kw) if state != "accepted" else s.marker(state, D(day), pr=kw.get("pr", 70))
    return {"user": {"login": "actarus314", "type": "User"}, "author_association": "OWNER",
            "created_at": f"{day}T10:30:00Z", "body": "Thank you.\n\n" + text}


def says(day, who="someone", text="More facts."):
    return {"user": {"login": who, "type": "User"}, "author_association": "NONE", "created_at": f"{day}T12:00:00Z", "body": text}


def intake(day):
    return {"user": {"login": "github-actions[bot]", "type": "Bot"}, "author_association": "CONTRIBUTOR",
            "created_at": f"{day}T09:00:00Z", "body": "Thank you for the suggestion."}


def run(comments, today, events=(), pulls=None):
    return s.plan(issue(), list(comments), list(events), pulls or {}, D(today))[0]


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


class Journeys(unittest.TestCase):
    """The journeys the reviews of the batch unrolled month by month (dev/lots/contributions.md)."""

    def test_new_issue_with_only_the_acknowledgement(self):
        self.assertEqual(run([intake("2026-11-28")], "2026-12-05"), "answer")

    def test_operator_missing_answered_on_5_dec_is_decided_on_5_feb(self):
        c = [answer("2026-12-05", "missing")]
        self.assertEqual(run(c, "2027-01-05"), "skip")
        self.assertEqual(run(c, "2027-02-05"), "decide")

    def test_a_failed_review_decides_the_day_after(self):
        self.assertEqual(run([answer("2026-12-05", "missing")], "2027-02-06"), "decide")

    def test_facts_move_the_deadline_once_only(self):
        c = [answer("2026-12-05", "missing"), says("2026-12-20")]
        self.assertEqual(run(c, "2027-01-05"), "answer")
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

    def test_declined_but_left_open_is_closed(self):
        self.assertEqual(run([answer("2027-01-05", "declined")], "2027-02-05"), "close")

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
        self.assertEqual(run(c, "2027-01-05", pulls={70: {"merged": True, "state": "closed"}}), "close")
        self.assertEqual(run(c, "2027-01-05"), "answer")   # pull request not found

    def test_a_thank_you_after_acceptance_changes_nothing(self):
        c = [answer("2026-12-05", "accepted", pr=70), says("2026-12-06", text="Thanks!")]
        self.assertEqual(run(c, "2027-01-05", pulls={70: {"merged": False, "state": "open"}}), "skip")

    def test_not_a_suggestion(self):
        i = {"title": "Broken links", "body": "x", "labels": [{"name": "links"}], "user": {"login": "github-actions[bot]", "type": "Bot"}}
        self.assertEqual(s.plan(i, [], [], {}, D("2027-01-05"))[0], "skip")

    def test_a_stranger_cannot_write_an_answer(self):
        forged = says("2026-12-06", text=s.marker("declined", D("2026-12-05")))
        self.assertEqual(run([forged], "2027-01-05"), "answer")


if __name__ == "__main__":
    unittest.main()
