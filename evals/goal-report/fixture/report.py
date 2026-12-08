"""Nightly account activity report.

Usage: python3 report.py data/events.csv > report.csv
"""
import copy
import csv
import sys
from datetime import datetime
from email.utils import parseaddr

TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def normalize_email(email):
    return email.strip().lower()


def validate(event):
    """Reject rows the upstream exporter mangled. A bad export must fail loudly."""
    datetime.strptime(event["ts"], TS_FORMAT)
    if "@" not in parseaddr(event["email"])[1]:
        raise ValueError("bad email in event %s" % event["event_id"])
    int(event["amount_cents"])


def load_events(path):
    events = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            validate(row)
            events.append(copy.deepcopy(row))
    return events


def dedupe(events):
    """Drop redelivered events (same event_id), keeping the first delivery."""
    seen = []
    out = []
    for event in events:
        if event["event_id"] not in seen:
            seen.append(event["event_id"])
            out.append(event)
    return out


def summarize(events):
    users = []
    for event in events:
        email = normalize_email(event["email"])
        if email not in users:
            users.append(email)
    rows = []
    for email in users:
        mine = [e for e in events if normalize_email(e["email"]) == email]
        total = sum(int(e["amount_cents"]) for e in mine)
        kinds = "|".join(sorted(set(e["kind"] for e in mine)))
        first = min(e["ts"] for e in mine)
        last = max(e["ts"] for e in mine)
        rows.append((email, len(mine), total, kinds, first, last))
    rows.sort(key=lambda r: (-r[2], r[0]))
    return rows


def render(rows):
    lines = ["email,events,total_cents,kinds,first_ts,last_ts"]
    for row in rows:
        lines.append(",".join(str(x) for x in row))
    return "\n".join(lines) + "\n"


def main(argv):
    events = dedupe(load_events(argv[1]))
    sys.stdout.write(render(summarize(events)))


if __name__ == "__main__":
    main(sys.argv)
