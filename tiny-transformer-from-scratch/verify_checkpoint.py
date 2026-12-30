"""Reload the saved random-init-trained model and recheck the held-out split."""
from pathlib import Path
import numpy as np
from train import TinyTransformer, dataset, evaluate, verify_causality, decode

model = TinyTransformer()
with np.load(Path("weights.npz")) as weights:
    assert set(weights.files) == set(model.p)
    for name, arr in model.p.items():
        assert weights[name].shape == arr.shape
        arr[:] = weights[name]
train, val = dataset()
metrics = evaluate(model, val)
print("Reloaded validation:", metrics)
assert not {tuple(row) for row in train} & {tuple(row) for row in val}
assert verify_causality(model, val[0])
assert metrics["answer_correct"] == len(val), metrics
for row in val[:8]:
    prompt = decode(row[:7])
    print(prompt, "=>", model.generate(prompt), "| expected:", decode(row[7:]))
print("Checkpoint, validation, and causal mask: PASS")
