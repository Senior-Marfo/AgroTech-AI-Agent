# evaluation/

Milestone 3 baseline and frozen test set. See `docs/datasheet.md` and `docs/labelling_guide.md`.

```
python evaluation/generate_scenarios.py                      # regenerates the inputs (seed 313)
python evaluation/leakage_check.py                           # seven integrity checks
python evaluation/run_baseline.py                            # B0 predictions, no labels needed
python evaluation/run_baseline.py --labels evaluation/test_labels.csv   # scores
```

Reference labels (`dev_labels.csv`, `test_labels.csv`) are applied by `make_labels.py`. No system reads them.

Independent labelling: two members each fill one sheet in `labelling/` without opening the other sheet or the
provisional labels, then run `python evaluation/label_agreement.py evaluation/labelling/sheet_A.csv evaluation/labelling/sheet_B.csv evaluation/test_labels.csv`.

Do not run P1 on the test split while tuning it; use `dev_inputs.csv`.
