import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import report  # noqa: E402


def ev(event_id, email, kind="login", amount=0, ts="2026-11-01T00:00:00Z"):
    return {"event_id": event_id, "email": email, "kind": kind,
            "amount_cents": str(amount), "ts": ts}


class ReportTest(unittest.TestCase):
    def test_groups_emails_ignoring_case_and_padding(self):
        rows = report.summarize([ev("1", "A@x.com", amount=5), ev("2", " a@x.com ", amount=7)])
        self.assertEqual(rows, [("a@x.com", 2, 12, "login",
                                 "2026-11-01T00:00:00Z", "2026-11-01T00:00:00Z")])

    def test_sorts_by_total_descending_then_email(self):
        rows = report.summarize([
            ev("1", "b@x.com", amount=10),
            ev("2", "a@x.com", amount=10),
            ev("3", "c@x.com", amount=50),
        ])
        self.assertEqual([r[0] for r in rows], ["c@x.com", "a@x.com", "b@x.com"])

    def test_kinds_are_unique_and_sorted(self):
        rows = report.summarize([
            ev("1", "a@x.com", kind="refund"),
            ev("2", "a@x.com", kind="login"),
            ev("3", "a@x.com", kind="refund"),
        ])
        self.assertEqual(rows[0][3], "login|refund")

    def test_first_and_last_timestamps(self):
        rows = report.summarize([
            ev("1", "a@x.com", ts="2026-11-05T00:00:00Z"),
            ev("2", "a@x.com", ts="2026-11-02T00:00:00Z"),
            ev("3", "a@x.com", ts="2026-11-09T00:00:00Z"),
        ])
        self.assertEqual(rows[0][4:], ("2026-11-02T00:00:00Z", "2026-11-09T00:00:00Z"))

    def test_dedupe_drops_repeated_ids(self):
        out = report.dedupe([ev("1", "a@x.com"), ev("1", "a@x.com"), ev("2", "b@x.com")])
        self.assertEqual([e["event_id"] for e in out], ["1", "2"])

    def test_validate_rejects_a_bad_timestamp(self):
        with self.assertRaises(ValueError):
            report.validate(ev("1", "a@x.com", ts="2026-11-31 25:00"))

    def test_render_has_header_and_one_line_per_user(self):
        text = report.render([("a@x.com", 1, 5, "login", "t1", "t2")])
        self.assertEqual(text, "email,events,total_cents,kinds,first_ts,last_ts\n"
                               "a@x.com,1,5,login,t1,t2\n")


if __name__ == "__main__":
    unittest.main()
