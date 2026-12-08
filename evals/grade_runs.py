"""Grade the kept workspaces of a `claude plugin eval --keep-temp --json FILE` run.

Usage: python3 evals/grade_runs.py RESULT_JSON [SUMMARY_JSON]
For every case whose folder has a grade.py, unseals each run's kept workspace,
grades it, and prints one line per run plus a pass count per arm.

Grading runs code the agent under test wrote. On macOS each grader runs under
sandbox-exec with no network and writes only in a fresh folder of its own;
elsewhere it runs unconfined, so only grade runs of plugins and agents you trust.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile


def confined(cmd, workdir):
    """Wrap cmd so it can write only inside workdir and has no network."""
    if not shutil.which("sandbox-exec"):
        print("warning: no sandbox-exec; grading runs agent-written code unconfined", file=sys.stderr)
        return cmd
    profile = ('(version 1)(allow default)(deny network*)(deny file-write*)'
               '(allow file-write* (subpath "%s") (literal "/dev/null"))' % os.path.realpath(workdir))
    return ["sandbox-exec", "-p", profile] + cmd


def run_confined(cmd, **kwargs):
    workdir = tempfile.mkdtemp(prefix="grade-")
    try:
        env = dict(os.environ, TMPDIR=workdir, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run(confined(cmd, workdir), capture_output=True, env=env, **kwargs)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def kept_workspace(trace_path):
    kept = os.path.dirname(os.path.dirname(trace_path))
    for path in (kept, os.path.join(kept, "sealed")):
        os.chmod(path, 0o700)  # the eval tool seals these; its notice says to open them this way
    return os.path.join(kept, "sealed", "home", "cwd")


def main(result_path, summary_path=None):
    if run_confined(["/usr/bin/true"]).returncode != 0:
        sys.exit("sandbox-exec cannot start here (already inside a sandbox?); run this outside it")
    result = json.load(open(result_path))
    rows = []
    for case in result["cases"]:
        grader = os.path.join(case["dir"], "grade.py")
        if not os.path.exists(grader):
            continue
        for arm, runs in case["arms"].items():
            for i, run in enumerate(runs, 1):
                row = {"case": case["name"], "arm": arm, "run": i, "turns": run.get("turns"),
                       "cost_usd": run.get("costUsd"), "error": run.get("error"),
                       "skill_fired": next((g["passed"] for g in run.get("graders", [])
                                            if g["name"] == "skill-fired"), None),
                       "eval_graders": {g["name"]: g["passed"] for g in run.get("graders", [])
                                        if g["name"] != "skill-fired"}}
                if run.get("tracePath"):
                    proc = run_confined([sys.executable, "-I", grader, kept_workspace(run["tracePath"])],
                                        text=True, timeout=1200)
                    try:
                        row["grade"] = json.loads(proc.stdout)
                    except ValueError:
                        row["grade"] = {"pass": False, "error": proc.stderr.strip()[-300:]}
                rows.append(row)
                checks = row.get("grade", {}).get("checks", {})
                print("%-12s %-7s run %d  outcome %-4s  fired %-5s  %s  eval %s" % (
                    row["case"], arm, i, "PASS" if row.get("grade", {}).get("pass") else "FAIL",
                    row["skill_fired"], {k: v["pass"] for k, v in checks.items()}, row["eval_graders"]))
    print()
    for key in sorted({(r["case"], r["arm"]) for r in rows}):
        mine = [r for r in rows if (r["case"], r["arm"]) == key]
        print("%-12s %-7s outcome passed %d/%d" % (key[0], key[1],
              sum(1 for r in mine if r.get("grade", {}).get("pass")), len(mine)))
    if summary_path:
        with open(summary_path, "w") as fh:
            json.dump(rows, fh, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
