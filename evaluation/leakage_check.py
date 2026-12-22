"""Training/evaluation leakage checks. Usage: python evaluation/leakage_check.py"""
import inspect
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_baseline as rb  # noqa: E402
from generate_scenarios import INPUT_FIELDS, generate  # noqa: E402


def checks() -> list:
    dev = rb.read_csv(HERE / "dev_inputs.csv")
    test = rb.read_csv(HERE / "test_inputs.csv")
    key = lambda r: tuple(r[f] for f in INPUT_FIELDS[1:])  # noqa: E731
    fresh = {s: [{k: str(v) for k, v in r.items()} for r in rows] for s, rows in generate().items()}
    frozen = dict(line.split()[::-1] for line in (HERE / "FROZEN.sha256").read_text().splitlines())
    source = inspect.getsource(rb.baseline)
    return [
        ("No case ID shared between dev and test",
         not {r["case_id"] for r in dev} & {r["case_id"] for r in test}),
        ("No identical input combination in both splits",
         not {key(r) for r in dev} & {key(r) for r in test}),
        ("No duplicate input combination within a split",
         len({key(r) for r in dev}) == len(dev) and len({key(r) for r in test}) == len(test)),
        ("Input files contain no reference columns",
         not any("reference" in c or "key_step" in c for r in dev + test for c in r)),
        ("Baseline code reads no evaluation file",
         "evaluation" not in source and "csv" not in source),
        ("Inputs regenerate exactly from seed 313", fresh["dev"] == dev and fresh["test"] == test),
        ("Input files match frozen hashes",
         all(frozen[n] == rb.sha256(HERE / n) for n in ("dev_inputs.csv", "test_inputs.csv"))),
    ]


if __name__ == "__main__":
    results = checks()
    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    raise SystemExit(0 if all(ok for _, ok in results) else 1)
