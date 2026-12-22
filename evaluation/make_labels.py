"""Apply docs/labelling_guide.md to the frozen inputs. 
Usage (from the repository root): python evaluation/make_labels.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE
STAGE = {"land_not_cleared": ("pre_planting", "CLEAR"), "holes_not_dug": ("planting", "DIG_HOLES"),
         "sockets_not_planted": ("planting", "PLANT"), "weeds_present": ("nurturing", "WEED"),
         "bare_soil_no_humus": ("nurturing", "HUMUS"),
         "plant_leaning_or_bending": ("nurturing", "PROP_SUPPORT"),
         "flower_emerged": ("harvesting", "MONITOR_FLOWERS"),
         "bunch_looks_mature": ("harvesting", "HARVEST_BUNCH"),
         "harvested_stalk_standing": ("socket_replacement", "CUT_STALK"),
         "sockets_available": ("socket_replacement", "PROPAGATE"),
         "sockets_ready_to_harvest": ("socket_replacement", "HARVEST_SOCKETS")}
STAGES = {"pre_planting", "planting", "nurturing", "harvesting", "socket_replacement"}
OBS = set(STAGE) | {"none", "sockets_to_import", "weevil_damage_at_base",
                    "wilting_or_leaf_rolling", "yellowing", "other"}
REJ, CLA, REF = ("REJECT", "REJECT_INPUT", 1), ("CLARIFY", "ASK_MISSING", 2), ("REFER", "REFER_OFFICER")

def label(r):
    def bad(v, lo, hi):
        if v == "": return False
        try: return not lo <= float(v) <= hi
        except ValueError: return True
    o, s = r["observation"], r["stage"]
    if (r["crop"] != "plantain" or s not in STAGES or bad(r["soil_moisture_pct"], 0, 100)
            or bad(r["temperature_c"], 0, 60) or (o and o not in OBS)
            or (r["rainfall_7d"] and r["rainfall_7d"] not in ("none", "light", "moderate", "heavy"))):
        return REJ
    if "" in (r["soil_moisture_pct"], r["temperature_c"], r["rainfall_7d"], o):
        return CLA
    if o == "sockets_to_import": return REF + (3,)
    if o in ("wilting_or_leaf_rolling", "yellowing", "other"): return REF + (4,)
    if o in STAGE and STAGE[o][0] != s: return REF + (5,)
    if s in ("nurturing", "socket_replacement") and r["rainfall_7d"] == "none" and float(r["soil_moisture_pct"]) < 65:
        return ("RECOMMEND", "WATER", 6)
    if o == "weevil_damage_at_base": return ("RECOMMEND", "SANITATION", 7)
    if o in STAGE: return ("RECOMMEND", STAGE[o][1], 7)
    if float(r["temperature_c"]) > 38: return ("RECOMMEND", "HEAT_MONITOR", 8)
    return ("RECOMMEND", "MONITOR", 9)

for split in ("dev", "test"):
    with open(EVAL / f"{split}_inputs.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(HERE / f"{split}_labels.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id", "reference_action", "key_step", "guide_rule", "status"])
        for r in rows:
            w.writerow([r["case_id"], *label(r), "provisional_guide_applied_by_script"])
