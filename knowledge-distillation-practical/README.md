# Knowledge Distillation — two real CPU experiments

A self-contained educational PyTorch lab inspired by the principle described in the [official PyTorch Knowledge Distillation tutorial](https://docs.pytorch.org/tutorials/beginner/knowledge_distillation_tutorial.html). The dataset, code, model definitions, diagrams, and experimental design in this lab are original. No API keys, external data, or GPU required.

## Setup

Python 3.12 and PyTorch 2.16.0+cpu were used. Install the platform-appropriate CPU wheel in an isolated environment:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu
python distill.py
python stronger_teacher.py
```

If the CPU index does not support your platform, see https://pytorch.org/get-started/locally/ for your platform.

## What each experiment tests

- Original multiclass task: six Gaussian features and a nonlinear categorical probability distribution. Training and held-out test samples use distinct fixed seeds.
- Teacher: MLP 6 → 64 → 32 → 3; 2,627 parameters. Student: MLP 6 → 8 → 3; 83 parameters.
- Both student copies have identical weights at initialization, same training data and batch order, same learning rate, same optimizer and 20 epochs.
- Baseline uses cross-entropy. Distillation combines cross-entropy (0.5) with KL divergence (0.5), softened teacher and student logits (T=3) and scales the KL loss by T². Teacher is trained first, switched to eval and frozen.
- Scenario A: all three models train from the same 3,000 labeled examples (Teacher 30 epochs).
- Scenario B: Teacher gets 20,500 labeled examples (500 shared with the students and 20,000 additional independent samples), Teacher 15 epochs. Both students see only the same 500 labeled examples.
- Both scenarios use the same independent 2,000-example test set and present both runs. Test set not used for training or tuning. This is one seeded demonstration, not a benchmark of all model architectures; a production experiment should also use a dedicated validation set, multiple seeds, and report confidence intervals.
- CPU inference benchmark uses 128 examples, one thread, warmup, torch.utils.benchmark.Timer.blocked_autorange, median wall time. Timings vary with hardware and concurrent load. FP32 parameter bytes exclude activations, runtime memory, and serialized metadata.

## Actual outcome on the local CPU

See included actual-output.txt, stronger-output.txt, results.json, and stronger-results.json.
Scenario A: 66.50% teacher, 66.60% baseline, 65.65% distilled; distillation was worse by 0.95 percentage points.
Scenario B: 67.40% teacher, 62.40% baseline, 64.10% distilled; distillation improved by 1.70 percentage points with more teacher training data.
Both assert identical student initialization and parameter count and unchanged frozen Teacher after distillation. Size is 10,508 FP32 bytes for teacher versus 332 for either student: about 31.65× smaller parameter storage. Distillation changes weights, not architecture; it does not guarantee better quality or lower latency.

All data is synthetic; no copyrighted assets or private information. The original lab is provided for educational use.
