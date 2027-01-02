# KV Cache: cache ON vs OFF
Original NumPy-only educational transformer. Randomly initialized weights and synthetic token IDs, not a trained language model. No paid model, API key, GPU, or model download is required.

## Run
Python 3.12 and NumPy 2.3.5 were used.
```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python kv_benchmark.py --json results.json
python -m unittest -v test_kv_benchmark.py
```

2 causal transformer layers, 4 attention heads, width 64, head dimension 16, learned random positional vectors, residual connections and MLP. Cache is stored per layer. Baseline recomputes full prefix; cached mode processes a prompt prefill then incremental one-token steps. Future positions masked. Both modes have identical weights, input, greedy decoding, and number of generated IDs.
Recorded output: 24 generated tokens, 7 alternating-order repeats after correctness run as warmup; median total wall time includes prefill. Numbers vary by hardware, implementation and workload. Both modes retain logits histories for assertions. Retained KV tensor payload excludes allocator overhead, weights, intermediate activations and all other memory. Last generated token has not yet been passed into the model, so cached length = prompt + generated - 1.

References:
- https://huggingface.co/docs/transformers/main/cache_explanation
- https://huggingface.co/docs/transformers/main/kv_cache
