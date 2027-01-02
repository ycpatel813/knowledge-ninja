"""Original small causal transformer, NumPy-only, synthetic IDs. No model/API downloads."""
import os
# One BLAS thread: predictable, comparable CPU-only experiment.
for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[var] = "1"
import argparse
import json
import platform
import statistics
from time import perf_counter
import numpy as np

H, D, LAYERS, VOCAB = 4, 16, 2, 64
WIDTH = H * D
SEED = 3101

def normalize(x):
    return (x - x.mean(axis=-1, keepdims=True)) / np.sqrt(
        x.var(axis=-1, keepdims=True) + np.float32(1e-5)
    )

def softmax(scores):
    exp = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)

class TinyTransformer:
    def __init__(self):
        rng = np.random.default_rng(SEED)
        def w(a, b):
            return (rng.standard_normal((a, b)) * np.sqrt(1 / a)).astype(np.float32)
        self.embedding = w(VOCAB, WIDTH)
        self.positions = w(1024, WIDTH)
        self.output = w(WIDTH, VOCAB)
        self.blocks = [
            (w(WIDTH, WIDTH), w(WIDTH, WIDTH), w(WIDTH, WIDTH), w(WIDTH, WIDTH),
             w(WIDTH, 128), w(128, WIDTH))
            for _ in range(LAYERS)
        ]

    def forward(self, ids, cache=None, use_cache=False):
        """Return next-token logits and independent K/V tensors per layer."""
        offset = 0 if cache is None else cache[0][0].shape[1]
        n = len(ids)
        x = self.embedding[ids] + self.positions[offset:offset + n]
        fresh_cache = []
        for i, (wq, wk, wv, wo, w1, w2) in enumerate(self.blocks):
            z = normalize(x)
            q = (z @ wq).reshape(n, H, D).transpose(1, 0, 2)
            k = (z @ wk).reshape(n, H, D).transpose(1, 0, 2)
            v = (z @ wv).reshape(n, H, D).transpose(1, 0, 2)
            if cache is not None:
                old_k, old_v = cache[i]
                k = np.concatenate((old_k, k), axis=1)
                v = np.concatenate((old_v, v), axis=1)
            # Mask future K/V for both prefill and decode, with actual position offset.
            query_positions = offset + np.arange(n)
            mask = np.arange(k.shape[1])[None, :] > query_positions[:, None]
            scores = q @ k.transpose(0, 2, 1) / np.float32(np.sqrt(D))
            weights = softmax(np.where(mask[None, :, :], -np.inf, scores))
            attn = (weights @ v).transpose(1, 0, 2).reshape(n, WIDTH)
            x = x + attn @ wo
            x = x + np.maximum(normalize(x) @ w1, 0) @ w2
            if use_cache:
                fresh_cache.append((k, v))
        return normalize(x[-1:]) @ self.output, fresh_cache if use_cache else None

def generate(model, prompt, steps, use_cache):
    ids = prompt.copy()
    cache = None
    history = []
    t0 = perf_counter()
    for j in range(steps):
        current = ids[-1:] if use_cache and j else ids
        logits, cache = model.forward(current, cache, use_cache)
        history.append(logits.copy())
        ids.append(int(np.argmax(logits)))
    elapsed = perf_counter() - t0
    kv_bytes = sum(k.nbytes + v.nbytes for k, v in cache) if cache else 0
    return ids[len(prompt):], history, elapsed, kv_bytes

def check(model, prompt, steps):
    a, la, _, no_bytes = generate(model, prompt, steps, False)
    b, lb, _, bytes_on = generate(model, prompt, steps, True)
    np.testing.assert_array_equal(a, b)
    np.testing.assert_allclose(la, lb, rtol=3e-4, atol=3e-4)
    max_error = float(np.max(np.abs(np.asarray(la) - np.asarray(lb))))
    # Last sampled token has not yet been passed into the attention layers.
    expected = 2 * LAYERS * H * D * (len(prompt) + steps - 1) * 4
    assert bytes_on == expected
    assert no_bytes == 0
    return a, max_error, bytes_on

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", default="results.json")
    args = parser.parse_args()
    model = TinyTransformer()
    id_rng = np.random.default_rng(SEED + 1)
    steps, repeats = 24, 7
    all_rows = []
    print(f"Python {platform.python_version()} | NumPy {np.__version__} | CPU | float32")
    print(f"{LAYERS} layers | {H} heads | head dim {D} | 1 BLAS thread")
    print(f"{steps} new IDs | {repeats} repeats | median wall time, includes prefill")
    print("Untrained model; synthetic IDs. Same weights and prompt in both modes.")
    for n in (32, 128, 256):
        prompt = id_rng.integers(VOCAB, size=n).tolist()
        output, max_err, payload = check(model, prompt, steps)
        off, on = [], []
        for i in range(repeats):
            for mode in (False, True) if i % 2 == 0 else (True, False):
                _, _, dt, _ = generate(model, prompt, steps, mode)
                (on if mode else off).append(dt * 1000)
        med_off, med_on = statistics.median(off), statistics.median(on)
        row = dict(prompt=n, steps=steps, repeats=repeats, off_ms=med_off, on_ms=med_on,
                   speedup=med_off / med_on, max_logit_error=max_err, same_ids=True,
                   kv_payload_bytes=payload, cached_tokens=n+steps-1,
                   off_runs_ms=off, on_runs_ms=on, output_ids=output)
        all_rows.append(row)
        print(f"Prompt {n:3} | OFF {med_off:8.2f} ms | ON {med_on:7.2f} ms | {med_off/med_on:5.2f}x")
        print(f"  Equal generated IDs: PASS | Max logit delta {max_err:.2e}")
        print(f"  KV payload {payload} bytes ({payload/1024:.1f} KiB) | OFF persistent KV 0")
    print("PASS: all exact ID, tolerance and cache-byte assertions.")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(dict(python=platform.python_version(), numpy=np.__version__, dtype="float32",
                       layers=LAYERS, heads=H, head_dim=D, rows=all_rows), f, indent=2)
if __name__ == "__main__":
    main()
