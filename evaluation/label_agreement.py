"""Compare two members' independent labels with each other and with the provisional labels.

    python evaluation/label_agreement.py sheet_A.csv sheet_B.csv test_labels.csv
"""
import csv
import sys
from collections import Counter


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return {r["case_id"]: (r["reference_action"].strip().upper(), r["key_step"].strip().upper())
                for r in csv.DictReader(handle)}


def kappa(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[k] * cy[k] for k in cx) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main(a_path, b_path, ref_path):
    a, b, ref = load(a_path), load(b_path), load(ref_path)
    ids = sorted(ref)
    blank = [i for i in ids if not all(a.get(i, ("", ""))) or not all(b.get(i, ("", "")))]
    if blank:
        raise SystemExit(f"Unfinished labels: {blank}")
    print(f"A vs B: agreement {sum(a[i] == b[i] for i in ids)}/{len(ids)}, "
          f"Cohen kappa {kappa([a[i] for i in ids], [b[i] for i in ids]):.3f}")
    for i in ids:
        if not a[i] == b[i] == ref[i]:
            print(f"resolve {i}: A={a[i]} B={b[i]} provisional={ref[i]}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
