# Smart Agricultural Advisory Agent for Plantain Smallholders (Team AgroTech)

DCIT 313, Semester 1, 2026/2027, University of Ghana. Route A: rule-based agent.
Status: **Milestone 3: baseline and frozen test set.** B0 results are in `results/`; P1 has not been run on the test split.

## Purpose
A rule-based agent turns a farmer's fixed-choice report (crop stage, soil moisture, temperature,
rainfall, one observation) into a preliminary action: `RECOMMEND`, `CLARIFY`, `REFER` to an extension
officer, or `REJECT`. It is **non-authoritative**: it never confirms a diagnosis and never gives
chemical or dosage advice. Research question and plan: see `docs/` and the M2 proposal.

## Stages and farmer tasks covered
Socket = sucker used as planting material. The rule base (`src/agro_agent/rules.json`) covers:

| Stage | Farmer tasks |
| --- | --- |
| `pre_planting` | Farm clearance; importation of sockets (referred to an officer) |
| `planting` | Making holes for sockets; planting sockets |
| `nurturing` | Weed control; placement of humus; watering if rains fail; support for plantain that bend over |
| `harvesting` | Flowering of plantain; monitoring of flowers; harvesting of matured plantain |
| `socket_replacement` | Cutting down the stalk of harvested plantain; watering the root system; propagation of sockets; harvesting of sockets |

Land clearing, planting holes, humus, flowering, bunch harvest and socket harvest have no validated source yet,
so the agent refers them to an extension officer.
Maize and other crops are out of scope (`REJECT`).

## Compare
- `B0` (`src/agro_agent/baseline.py`): independent single-threshold alerts, no abstention.
- `P1` (`src/agro_agent/agent.py`): stage-aware rules, priority ranking, clarify/refer/reject.
  Rules live in `src/agro_agent/rules.json`; each names its source or is marked as a safeguard or default rule. B0 cut-offs (65 % available soil water,
  38 C) come from the FAO banana page, used as a proxy for plantain.

## Setup and run
Python 3.10+ is enough; the agent uses only the standard library.

```
pip install -r requirements.txt        # pytest only
python -m pytest                       # automated checks
PYTHONPATH=src python -m agro_agent.cli examples/case_normal.json
PYTHONPATH=src python -m agro_agent.cli examples/case_ambiguous.json
PYTHONPATH=src python -m agro_agent.cli examples/case_failure.json
python evaluation/generate_scenarios.py   # frozen inputs (seed 313)
python evaluation/leakage_check.py
python evaluation/run_baseline.py          # add --labels evaluation/test_labels.csv to score
```

The three example cases are the normal, ambiguous and failure traces that will be extended into
the three end-to-end traced cases required by the Handbook.

## Layout
```
src/agro_agent/    schema, baseline B0, agent P1, rules.json, logger, cli
tests/             automated checks (normal, boundary, failure)
evaluation/        generator, frozen inputs, baseline runner, leakage and labelling checks
data/README.md     provenance, licence and permission status of every source
results/           baseline predictions, metrics, failures, execution record
docs/              sources, ethics tracker, datasheet, labelling guide
ai_use_log.md      AI assistance and verification record
```

## Safety and privacy
No personal data is collected or stored. Logs hold only case ID, system, action, rule IDs and
reasons. No API keys or tokens belong in this repository.
