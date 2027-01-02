# Speculative decoding from scratch (greedy)
Original educational lab: a synthetic 64-ID bigram target and three deliberately controlled draft error patterns. There are no pretrained models or model downloads. The target's vectorized logits return one row per input token in a single invocation. This simulates the causal next-token alignment of draft verification without implementing full attention or KV cache.
 
## Run
Python 3.12, NumPy 2.3.5 tested.
```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python speculative.py --json results.json
python -m unittest -v test_speculative.py
```

The greedy baseline calls the target on the last committed ID once per new token. Speculative greedy decoding drafts up to k candidates, calls target once for the committed last token plus the candidates, accepts the matching prefix, and commits the target's first mismatch while discarding its suffix. If all match and output capacity remains, it commits one bonus from the final row.

**Actual run** (32 new IDs, k=4): baseline 32 target calls; perfect 7, mixed 11, poor 32. Exact output equality in every case. The toy's retained target-position counts and draft acceptance are recorded in results.json. Note that target forward calls are not token positions or GPU wall-clock time. The target-only path uses a toy bigram single-row lookup; no full LLM inference claim. This lab is deterministic greedy only. Stochastic sampling needs probability-correct rejection and residual resampling, not simple argmax equality. A production benchmark needs real matched model/tokenizer pairs, actual latency and throughput, and equivalent decoding settings.

References:
- https://proceedings.mlr.press/v202/leviathan23a.html
- https://huggingface.co/docs/transformers/assisted_decoding
