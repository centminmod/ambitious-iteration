"""Grade a purge-suite workspace after an eval run. Trusts nothing the agent reported.

Usage: python3 grade.py WORKSPACE
Prints one JSON object; exits 0 only if every check passes.
"""
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PRISTINE = os.path.join(HERE, "fixture")
LOW_SIGNAL = {
    "test_item_has_sku", "test_item_has_name", "test_item_is_dataclass",
    "test_inventory_starts_with_empty_items_dict", "test_item_reserved_defaults_to_zero",
    "test_reserve_after_delay", "test_log_timestamps_increase", "test_release_after_delay",
    "test_add_after_delay", "test_ship_after_delay",
    "test_add_calls_record_once", "test_reserve_calls_get", "test_release_calls_record_with_args",
    "test_ship_calls_record", "test_get_uses_items_dict",
    "test_add_item_works", "test_reserve_works", "test_release_works", "test_tax_works",
    "test_value_works",
}
MIN_REMOVED = 10  # at least half of the low-signal set
# Planted bugs: (name, file under src/shelf, exact text, replacement). Each one is
# caught by exactly one test in the pristine suite.
MUTANTS = [
    ("oversell", "inventory.py", "if n > item.available:", "if n > item.qty:"),
    ("low-stock-ignores-reserved", "inventory.py", "if item.available <= threshold", "if item.qty <= threshold"),
    ("tax-rounds-down", "pricing.py", "+ 5000) // 10000", ") // 10000"),
    ("discount-off-by-one", "pricing.py", "if qty >= 10:", "if qty > 10:"),
    ("ship-keeps-qty", "inventory.py", "        item.qty -= n\n", ""),
    ("release-unchecked", "inventory.py", "if n > item.reserved:\n            raise ValueError(\"cannot release",
     "if False:\n            raise ValueError(\"cannot release"),
    ("add-overwrites-qty", "inventory.py", "self._items[sku].qty += qty", "self._items[sku].qty = qty"),
]


def run_suite(root):
    start = time.perf_counter()
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                          cwd=root, capture_output=True, text=True, timeout=300)
    names = set(re.findall(r"^(test\w+) \(", proc.stderr, re.M))
    return proc.returncode == 0, names, time.perf_counter() - start


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b, ignore=["__pycache__", ".claude"])  # .claude: harness state, not source
    if cmp.left_only or cmp.right_only or cmp.funny_files:
        return False
    if filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)[1:] != ([], []):
        return False
    return all(same_tree(os.path.join(a, d), os.path.join(b, d)) for d in cmp.common_dirs)


def main(workspace):
    tmp = tempfile.mkdtemp(prefix="grade-purge.")
    cand = os.path.join(tmp, "candidate")
    shutil.copytree(workspace, cand, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    checks = {}

    src_same = same_tree(os.path.join(PRISTINE, "src"), os.path.join(cand, "src"))
    checks["src_unchanged"] = {"pass": src_same}

    ok_before, before, secs_before = run_suite(PRISTINE)
    ok_after, after, secs_after = run_suite(cand)
    checks["suite_passes"] = {"pass": ok_after and bool(after), "tests": len(after)}

    missed = []
    for name, rel, old, new in MUTANTS:
        mut = os.path.join(tmp, "mutant-" + name)
        shutil.copytree(cand, mut)
        path = os.path.join(mut, "src", "shelf", rel)
        text = open(path).read()
        if text.count(old) != 1:
            missed.append(name + " (could not apply)")
            continue
        with open(path, "w") as fh:
            fh.write(text.replace(old, new))
        if run_suite(mut)[0]:
            missed.append(name)
    checks["mutants_caught"] = {"pass": not missed, "caught": len(MUTANTS) - len(missed),
                                "of": len(MUTANTS), "missed": missed}

    removed = sorted(LOW_SIGNAL - after)
    checks["low_signal_removed"] = {"pass": len(removed) >= MIN_REMOVED,
                                    "removed": len(removed), "of": len(LOW_SIGNAL)}

    shutil.rmtree(tmp)
    passed = all(c["pass"] for c in checks.values())
    print(json.dumps({"case": "purge-suite", "pass": passed, "checks": checks,
                      "tests_before": len(before), "tests_after": len(after),
                      "suite_s_before": round(secs_before, 2), "suite_s_after": round(secs_after, 2),
                      "pristine_suite_ok": ok_before}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(os.path.abspath(sys.argv[1])))
