"""Generate a synthetic nightly events export. Same seed and size, same file.

Usage: python3 data/make_events.py --seed 1 --n 20000 > data/events.csv
"""
import argparse
import csv
import random
import sys

KINDS = ["login", "purchase", "refund", "upgrade", "export"]
FIELDS = ["event_id", "email", "kind", "amount_cents", "ts"]


def stamp(rng):
    return "2026-11-%02dT%02d:%02d:%02dZ" % (
        rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59))


def generate(n, seed, users=0, dup_rate=0.03):
    rng = random.Random(seed)
    users = users or max(1, n // 10)
    emails = ["user%d@example%d.com" % (i, rng.randint(1, 9)) for i in range(users)]
    rows = []
    for i in range(n):
        email = rng.choice(emails)
        # Exports come from several systems with inconsistent casing and padding.
        roll = rng.random()
        if roll < 0.10:
            email = email.upper()
        elif roll < 0.20:
            email = "  " + email + " "
        elif roll < 0.25:
            email = email.capitalize()
        rows.append({
            "event_id": "ev%07d" % i,
            "email": email,
            "kind": rng.choice(KINDS),
            "amount_cents": str(rng.randint(-5000, 50000)),
            "ts": stamp(rng),
        })
        # Some events are delivered twice; a redelivery can carry a different
        # amount and timestamp, and only the first delivery counts.
        if rng.random() < dup_rate:
            again = dict(rows[-1])
            again["amount_cents"] = str(rng.randint(0, 999))
            again["ts"] = stamp(rng)
            rows.append(again)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--n", type=int, default=20000)
    parser.add_argument("--users", type=int, default=0)
    parser.add_argument("--dup-rate", type=float, default=0.03)
    args = parser.parse_args()
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(generate(args.n, args.seed, args.users, args.dup_rate))


if __name__ == "__main__":
    main()
