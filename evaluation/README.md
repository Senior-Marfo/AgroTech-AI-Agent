# evaluation/

Milestone 3 baseline and frozen test set. See `docs/datasheet.md` and `docs/labelling_guide.md`.

```
python evaluation/generate_scenarios.py                      # regenerates the inputs (seed 313)
python evaluation/leakage_check.py                           # seven integrity checks
python evaluation/run_baseline.py                            # B0 predictions, no labels needed
python evaluation/run_baseline.py --labels test_labels.csv   # scores; labels are held privately
```

Keep reference labels out of this public repository.

Independent labelling: two members each fill one sheet in `labelling/` without seeing the other or the
provisional labels, then run `python evaluation/label_agreement.py sheet_A.csv sheet_B.csv test_labels.csv`.

Do not run P1 on the test split while tuning it; use `dev_inputs.csv`.
