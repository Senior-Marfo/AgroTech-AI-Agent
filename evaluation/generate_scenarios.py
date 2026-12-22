"""Seeded, stratified generator for the synthetic plantain evaluation inputs (seed 313).

Writes dev_inputs.csv (30 cases) and test_inputs.csv (60 cases). No reference answers are
written here. All rows are SIMULATED.

Usage (from the repository root):  python evaluation/generate_scenarios.py
"""
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from agro_agent.schema import RAINFALL_7D, STAGES  # noqa: E402

SEED = 313
INPUT_FIELDS = ["case_id", "crop", "stage", "soil_moisture_pct", "temperature_c",
                "rainfall_7d", "observation"]
COLUMNS = INPUT_FIELDS[:1] + ["category", "subtype"] + INPUT_FIELDS[1:]

STAGE_OBS = {
    "pre_planting": ["none", "land_not_cleared", "weevil_damage_at_base", "land_not_cleared"],
    "planting": ["none", "holes_not_dug", "sockets_not_planted", "weevil_damage_at_base"],
    "nurturing": ["weeds_present", "bare_soil_no_humus", "plant_leaning_or_bending", "none"],
    "harvesting": ["flower_emerged", "bunch_looks_mature", "none", "weevil_damage_at_base"],
    "socket_replacement": ["harvested_stalk_standing", "sockets_available",
                           "sockets_ready_to_harvest", "none"],
}
WATER_STAGES = ("nurturing", "socket_replacement")
UNEXPLAINED = ["wilting_or_leaf_rolling", "yellowing", "other"]
FIELDS = ["soil_moisture_pct", "temperature_c", "rainfall_7d", "observation"]

# (normal cases per stage, ambiguous subtype counts, failure subtype counts)
PLAN = {
    "dev": (2, {"missing_field": 4, "unexplained_sign": 3, "wrong_stage": 2, "socket_import": 1},
            {"other_crop": 4, "unknown_stage": 2, "impossible_value": 2, "invalid_entry": 2}),
    "test": (4, {"missing_field": 8, "unexplained_sign": 5, "wrong_stage": 5, "socket_import": 2},
             {"other_crop": 7, "unknown_stage": 5, "impossible_value": 5, "invalid_entry": 3}),
}


def _base(rng, stage=None):
    stage = stage or rng.choice(STAGES)
    return {
        "crop": "plantain",
        "stage": stage,
        "soil_moisture_pct": round(rng.uniform(10, 100), 1),
        "temperature_c": round(rng.uniform(22, 42), 1),
        "rainfall_7d": rng.choice(RAINFALL_7D),
        "observation": rng.choice(STAGE_OBS[stage]),
    }


def _normal(rng, per_stage):
    for stage in STAGES:
        observations = rng.sample(STAGE_OBS[stage], per_stage)
        for i, observation in enumerate(observations):
            row = _base(rng, stage)
            row["observation"] = observation
            # Water stages: force one dry-and-depleted case and one dry-but-moist case.
            if stage in WATER_STAGES and i < 2:
                row["rainfall_7d"] = "none"
                low, high = (10, 64.9) if i == 0 else (65, 100)
                row["soil_moisture_pct"] = round(rng.uniform(low, high), 1)
            yield "dry_contrast" if stage in WATER_STAGES and i < 2 else stage, row


def _ambiguous(rng, counts):
    for subtype, count in counts.items():
        for i in range(count):
            row = _base(rng)
            if subtype == "missing_field":
                row[FIELDS[i % len(FIELDS)]] = ""
            elif subtype == "unexplained_sign":
                row["observation"] = UNEXPLAINED[i % len(UNEXPLAINED)]
            elif subtype == "wrong_stage":
                own = set(STAGE_OBS[row["stage"]])
                others = sorted({o for v in STAGE_OBS.values() for o in v} - own)
                row["observation"] = rng.choice(others)
            else:
                row["stage"], row["observation"] = "pre_planting", "sockets_to_import"
            yield subtype, row


def _failure(rng, counts):
    for subtype, count in counts.items():
        for i in range(count):
            row = _base(rng)
            if subtype == "other_crop":
                row["crop"] = rng.choice(("maize", "cassava", "tomato"))
            elif subtype == "unknown_stage":
                row["stage"] = "unknown"
            elif subtype == "impossible_value":
                field, value = [("temperature_c", 999), ("soil_moisture_pct", 150),
                                ("soil_moisture_pct", -5)][i % 3]
                row[field] = value
            else:
                field, value = [("rainfall_7d", "torrential"), ("temperature_c", "hot"),
                                ("observation", "spray_advice_wanted")][i % 3]
                row[field] = value
            yield subtype, row


def _key(row):
    return tuple(str(row[f]) for f in INPUT_FIELDS[1:])


def generate(seed: int = SEED) -> dict:
    """Return {"dev": rows, "test": rows}; no input combination appears twice."""
    rng = random.Random(seed)
    seen, splits, n = set(), {}, 0
    for split, (per_stage, ambiguous, failure) in PLAN.items():
        rows = []
        for category, maker in (("normal", _normal(rng, per_stage)),
                                ("ambiguous", _ambiguous(rng, ambiguous)),
                                ("failure", _failure(rng, failure))):
            for subtype, values in maker:
                n += 1
                assert _key(values) not in seen, "duplicate scenario"
                seen.add(_key(values))
                rows.append({"case_id": f"S{n:03d}", "category": category,
                             "subtype": subtype, **values})
        splits[split] = rows
    return splits


def main() -> None:
    for split, rows in generate().items():
        out = HERE / f"{split}_inputs.csv"
        with open(out, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(f"Wrote {len(rows)} {split} scenarios to {out}")


if __name__ == "__main__":
    main()
