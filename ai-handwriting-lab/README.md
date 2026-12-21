# Can better training examples fix messy handwriting?

## Run the lab yourself

Save `handwriting_lab.py` and open a terminal in its folder. Tested with
Python 3.12 and Pillow 13.0.0. On Windows, use `py -3` instead of `python`
if that is how you start Python.

```sh
python -m pip install Pillow==13.0.0
python handwriting_lab.py --extra-variants 0
python handwriting_lab.py
```

The first run compares the baseline to itself, so you should see
`4/6 -> 4/6`. The default run appends eight variations of each of two new
training-only shapes labeled 1, for a total of 88 training images instead
of 72. It compares both versions on the same six synthetic test drawings.
No API key or external dataset is needed.

| Case | Intended digit | Before (72) | After (88) |
|---|---:|---:|---:|
| A | 7 | 7 | 7 |
| B | 9 | 9 | 9 |
| C | 1 | 7 | 7 |
| D | 1 | 9 | 1 |
| E | 7 | 7 | 7 |
| F | 9 | 9 | 9 |

The revised training set fixes D, but still misclassifies the opening
drawing C. This is four versus five correct on **six synthetic test
cases**, not a benchmark or evidence of general accuracy.

## Make your own change

- Change the number of augmented samples per new training template, for
  example: `python handwriting_lab.py --extra-variants 4`.
- Then add a new training style to `ANGLED_ONES`, not to the tests. Use
  pixel coordinates from 0 to 99. Add separate unfamiliar drawings to
  `HOLDOUT` to test whether the change generalizes. If you keep tuning
  against a test set, reserve a fresh one for your final check.
- The 3-nearest-neighbor classifier compares normalized 20×20 grayscale
  arrays using Euclidean distance and takes the majority vote. The model
  and voting rule stay fixed; only its stored examples change.
- For JSON output, run `python handwriting_lab.py --json`.
