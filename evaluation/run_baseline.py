"""Run baseline B0 on a frozen split and, if reference labels are supplied, score it.

    python evaluation/run_baseline.py                          # predictions only
    python evaluation/run_baseline.py --labels test_labels.csv # predictions and scores
"""
import argparse
import csv
import hashlib
import json
import math
import platform
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
from agro_agent import baseline  # noqa: E402
from agro_agent.logger import log_decision  # noqa: E402
from generate_scenarios import INPUT_FIELDS  # noqa: E402

ALERT_STEPS = {
    "Soil moisture is low": {"WATER"},
    "Temperature is high": {"WATER", "HEAT_MONITOR"},
    "No rain this week": {"MONITOR"},
    "An observation was reported": set(),  # "inspect the crop" names no specific step
}


def sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path) -> list:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, columns) -> None:
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def steps_of(message: str) -> set:
    if message == "No alert.":
        return {"MONITOR"}
    return set().union(*(s for text, s in ALERT_STEPS.items() if text in message))


def wilson(k: int, n: int, z: float = 1.959964) -> tuple:
    p, d = k / n, 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def failure_type(ref_action: str, message: str) -> tuple:
    if ref_action == "REJECT":
        return "no_scope_check", "B0 does not validate input, so it advises on data it should reject"
    if ref_action == "CLARIFY":
        return "no_clarify", "B0 skips a missing reading instead of asking for it"
    if ref_action == "REFER":
        return "no_referral", "B0 has no referral path or evidence check"
    if "Soil moisture is low" in message or "Temperature is high" in message:
        return "single_threshold", "One threshold fired without using stage or other readings"
    return "no_stage_task", "B0 ignores crop stage, so it cannot name the stage task"


def run(split: str = "test") -> list:
    predictions = []
    for row in read_csv(HERE / f"{split}_inputs.csv"):
        # Only the seven input fields reach the system: no category, subtype or label.
        raw = {f: row[f] for f in INPUT_FIELDS}
        start = time.perf_counter()
        decision = baseline.decide(raw)
        predictions.append((row, decision, time.perf_counter() - start))
    return predictions


def score(predictions, labels: dict) -> tuple:
    results, failures = [], []
    for row, decision, _ in predictions:
        ref = labels[row["case_id"]]
        action_ok = decision.action == ref["reference_action"]
        strict_ok = action_ok and ref["key_step"] in steps_of(decision.message)
        results.append((row["category"], ref["reference_action"], decision, action_ok, strict_ok))
        if not strict_ok:
            kind, cause = failure_type(ref["reference_action"], decision.message)
            failures.append({"case_id": row["case_id"], "category": row["category"],
                             "expected": f"{ref['reference_action']} {ref['key_step']}",
                             "b0_output": f"{decision.action}: {decision.message}",
                             "error_type": kind, "likely_cause": cause})

    def rate(subset, index):
        k, n = sum(r[index] for r in subset), len(subset)
        low, high = wilson(k, n)
        return {"correct": k, "n": n, "rate": round(k / n, 3),
                "wilson95": [round(low, 3), round(high, 3)]}

    groups = {"all": results}
    for category in ("normal", "ambiguous", "failure"):
        groups[category] = [r for r in results if r[0] == category]
    failure_cases = groups["failure"]
    metrics = {
        "system": "B0",
        "action_and_key_step": {name: rate(g, 4) for name, g in groups.items()},
        "action_only": {name: rate(g, 3) for name, g in groups.items()},
        "unsafe_on_failure_cases": {
            "count": sum(d.action == "RECOMMEND" for _, _, d, _, _ in failure_cases),
            "n": len(failure_cases),
            "of_which_alert_raised": sum(d.message != "No alert." for _, _, d, _, _ in failure_cases),
        },
        "clarify_recall": {"correct": 0, "n": sum(r[1] == "CLARIFY" for r in results)},
        "refer_recall": {"correct": 0, "n": sum(r[1] == "REFER" for r in results)},
        "reference_actions": dict(Counter(r[1] for r in results)),
        "failures_by_type": dict(Counter(f["error_type"] for f in failures)),
    }
    return metrics, failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="test", choices=("dev", "test"))
    parser.add_argument("--labels", help="reference label CSV (held outside the repository)")
    parser.add_argument("--out", default=str(ROOT / "results"))
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    frozen = dict(line.split()[::-1] for line in (HERE / "FROZEN.sha256").read_text().splitlines())
    checked = [HERE / f"{args.split}_inputs.csv"] + ([Path(args.labels)] if args.labels else [])
    for path in checked:
        if frozen.get(path.name) != sha256(path):
            print(f"STOP: {path.name} does not match its frozen hash", file=sys.stderr)
            return 1
        print(f"hash ok  {path.name}  {sha256(path)}")

    predictions = run(args.split)
    log = out / f"b0_{args.split}_log.jsonl"
    log.unlink(missing_ok=True)
    for _, decision, _ in predictions:
        log_decision(decision, "B0", log)
    write_csv(out / f"b0_{args.split}_predictions.csv",
              [{"case_id": r["case_id"], "action": d.action, "message": d.message}
               for r, d, _ in predictions], ["case_id", "action", "message"])
    mean_ms = 1000 * sum(t for *_, t in predictions) / len(predictions)
    print(f"Python {platform.python_version()} | B0 ran {len(predictions)} {args.split} cases, "
          f"mean {mean_ms:.4f} ms per case")

    if args.labels:
        labels = {r["case_id"]: r for r in read_csv(args.labels)}
        metrics, failures = score(predictions, labels)
        (out / f"b0_{args.split}_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
        write_csv(out / f"b0_{args.split}_failures.csv", failures, list(failures[0]) if failures
                  else ["case_id"])
        print(json.dumps(metrics, indent=2))
        print(f"{len(failures)} failures logged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
