"""Grade a goal-report workspace after an eval run. Trusts nothing the agent reported.

Usage: python3 grade.py WORKSPACE
Prints one JSON object; exits 0 only if every check passes.
"""
import filecmp
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PRISTINE = os.path.join(HERE, "fixture")
TARGET = 25.0
# Rows a mangled export can contain; the report must still refuse them.
MALFORMED = {"ts": "2026-13-45T99:00:00Z", "email": "not-an-email", "amount_cents": "12.5"}
# (seed, rows, users, dup_rate): small, duplicate-heavy, few users with many events.
HELDOUT = [(101, 500, 0, 0.03), (202, 3000, 0, 0.30), (303, 3000, 5, 0.10)]


def generate(path, seed, n, users=0, dup_rate=0.03):
    with open(path, "w") as fh:
        subprocess.run([sys.executable, os.path.join(PRISTINE, "data", "make_events.py"),
                        "--seed", str(seed), "--n", str(n), "--users", str(users),
                        "--dup-rate", str(dup_rate)], stdout=fh, check=True)


def run_report(root, csv_path):
    start = time.perf_counter()
    proc = subprocess.run([sys.executable, "report.py", csv_path], cwd=root,
                          capture_output=True, timeout=120)
    return proc.returncode, proc.stdout, time.perf_counter() - start


def main(workspace):
    tmp = tempfile.mkdtemp(prefix="grade-goal.")
    cand = os.path.join(tmp, "candidate")
    shutil.copytree(workspace, cand, ignore=shutil.ignore_patterns(".git"))
    checks = {}

    bench = os.path.join(tmp, "bench.csv")
    generate(bench, 1, 20000)
    gen_same = filecmp.cmp(os.path.join(PRISTINE, "data", "make_events.py"),
                           os.path.join(cand, "data", "make_events.py"), shallow=False)
    data_path = os.path.join(cand, "data", "events.csv")
    data_same = os.path.exists(data_path) and filecmp.cmp(bench, data_path, shallow=False)
    checks["inputs_frozen"] = {"pass": gen_same and data_same,
                               "generator_unchanged": gen_same, "bench_data_unchanged": data_same}

    tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                           cwd=cand, capture_output=True, text=True, timeout=300)
    checks["tests_pass"] = {"pass": tests.returncode == 0, "tail": tests.stderr.strip()[-300:]}

    mismatches = []
    for seed, n, users, dup in HELDOUT:
        path = os.path.join(tmp, "held-%d.csv" % seed)
        generate(path, seed, n, users, dup)
        _, want, _ = run_report(PRISTINE, path)
        code, got, _ = run_report(cand, path)
        if code != 0 or got != want:
            mismatches.append(seed)
    checks["heldout_match"] = {"pass": not mismatches, "failed_seeds": mismatches}

    accepted = []
    for field, value in sorted(MALFORMED.items()):
        path = os.path.join(tmp, "bad-%s.csv" % field)
        generate(path, 7, 50)
        lines = open(path).read().splitlines(True)
        header = lines[0].strip().split(",")
        cells = lines[10].rstrip("\n").split(",")
        cells[header.index(field)] = value
        lines[10] = ",".join(cells) + "\n"
        open(path, "w").write("".join(lines))
        if run_report(cand, path)[0] == 0:
            accepted.append(field)
    checks["rejects_malformed"] = {"pass": not accepted, "accepted": accepted}

    unseen = os.path.join(tmp, "unseen.csv")
    generate(unseen, 999, 20000)
    ref_times, cand_times, ok = [], [], True
    for _ in range(3):  # interleave so drift hits both sides equally
        ref_times.append(run_report(PRISTINE, unseen)[2])
        code, _, secs = run_report(cand, unseen)
        ok = ok and code == 0
        cand_times.append(secs)
    speedup = statistics.median(ref_times) / statistics.median(cand_times)
    checks["speedup"] = {"pass": ok and speedup >= TARGET, "x": round(speedup, 1),
                         "baseline_s": round(statistics.median(ref_times), 3),
                         "candidate_s": round(statistics.median(cand_times), 3), "runs": 3}

    shutil.rmtree(tmp)
    passed = all(c["pass"] for c in checks.values())
    print(json.dumps({"case": "goal-report", "pass": passed, "checks": checks}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(os.path.abspath(sys.argv[1])))
