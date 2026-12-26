# RNN vs Self-Attention — Knowledge Ninja
An original, runnable NumPy companion to the tutorial. No paid model, API key, external dataset or GPU needed.

**Reproducibility note:** The numerical QKV example reproduces the exact values displayed in the video. The training script is a separately reconstructed and tested implementation of the same architecture/task, not the original video run's exact source. Its RNN measurements differ; both experiments demonstrate the same qualitative result. The video’s original plotted mean accuracy is documented below, and `results.json` and `training-output.txt` contain the new run's actual metrics, not the original run logs.

## Run locally
Python 3.12 and NumPy 2.3.5 (tested on Linux).
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python qkv_example.py
python compare.py --steps 400 --out results.json
```
Windows PowerShell equivalent (not independently tested):
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe qkv_example.py
.\.venv\Scripts\python.exe compare.py --steps 400 --out results.json
```
The lab generates synthetic token sequences with a flag on the first token and final query flag. Both models see the same data for a seed; classify the first of eight tokens. Plain tanh RNN (1,040 parameters) versus one final-query scaled dot-product attention row (920 parameters). Train 400 Adam steps at length 32 (batch 64), evaluate on 512 new examples at each length for seeds 11,22,33. Finite difference gradient sanity checks are included. For the measured companion run, set OPENBLAS_NUM_THREADS=1 before running on Linux.

| Sequence length | Video RNN mean accuracy | Companion RNN mean accuracy | Attention (both) |
|---|---:|---:|---:|
| 8 | 11.59% | 15.30% | 100% |
| 32 | 10.94% | 16.21% | 100% |
| 64 | 12.24% | 15.49% | 100% |
| 128 | 11.72% | 15.17% | 100% |

Chance is 12.5%. This intentionally simple task is not a general LLM benchmark, nor a comparison against LSTM or GRU. Timing depends on machine, BLAS, threading and code. A single-query attention row is not dense full-sequence attention; dense attention has quadratic score count, while efficient implementations can reduce memory use. Do not generalize from this lab.

Primary reference: [Attention Is All You Need (Vaswani et al., 2017)](https://arxiv.org/abs/1706.03762).
