# Knowledge Ninja: Train a Tiny Transformer from Scratch

Learn next-token language-model training end to end without downloading a pretrained model or using an API key. This is an original toy educational demonstration, not a production LLM or a performance claim about large language models.

## Run locally

Tested using Python 3.12.16, NumPy 2.3.5, CPU.

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell instead:
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python train.py
python verify_checkpoint.py
```

Set `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` (or the equivalent PowerShell environment variables) for predictable CPU use on small arrays.

The included `training.log`, `results.json`, `train.txt`, `validation.txt`, `weights.npz`, and `checkpoint-verification.log` are outputs of the actual local run. Re-running `train.py` overwrites these local training artifacts. The RNG seed is fixed; results may vary slightly with numerical libraries/hardware.

## Architecture

- Word tokenizer with 28 tokens, including begin/end markers.
- Trainable token and position embeddings, 32 channels, sequence context length 8.
- One pre-normalized single-head masked self-attention block with trainable Q, K, V, and output projections, residual connection, feed-forward width 64 with ReLU and a second residual connection.
- Final layer normalization and 28-logit output head.
- Trainable parameters: 10,556. All parameter arrays update; nothing imported from an external checkpoint.
- Full next-token cross-entropy; manual NumPy backpropagation and Adam.
- Numerical finite-difference gradient check over 54 sampled coordinates; causality test verifies changing future tokens cannot change earlier logits.

## Dataset, split, and results

The vocabulary and eight synthetic color/category→answer rules are intentionally small. Each rule is combined with five styles and five context words for 200 nine-token sequences. For every rule, hold out matching style/context indexes, yielding 160 training and 40 validation rows with no duplicate exact sequences. The style/context pairs are unseen but the underlying eight rules and tokens are represented in training. The explicit rule table is used only to construct data, not to generate predictions.

Training logs and held-out next-answer accuracy:

| Checkpoint | Train CE loss | Validation CE loss | Validation answer |
|---:|---:|---:|---:|
| 0 | 3.8772 | 3.8827 | 0/40 |
| 100 | 0.7598 | 0.9768 | 20/40 |
| 150 | 0.6745 | 0.9254 | 40/40 |
| 400 | 0.6499 | 0.9770 | 40/40 |

Loss is mean next-token cross-entropy across all positions, whereas the reported answer accuracy is **only** greedy prediction at the answer position (after the arrow). The validation loss increases slightly after its lowest checkpoint even as answer accuracy stays perfect: random prefix tokens also contribute to the training objective. Thus this run is not an evaluation of general language ability, unseen knowledge or real-world accuracy. Use independent train/validation/test splits and select checkpoints on validation for substantive training; we did not use these held-out rows in any gradient update.

At inference, the model appends one greedy next token, then repeats until the end marker or the generation limit. Example after training: `<bos> please today ask red fruit ->` → `cherry <eos>`.

## Reference

- Ashish Vaswani et al., “Attention Is All You Need” (2017): https://arxiv.org/abs/1706.03762 — scaled dot-product attention, masking, embeddings and Transformer architecture. Our toy decoder is a simplified implementation, not a replication of the original encoder-decoder.
- OpenAI, “Better language models and their implications”: https://openai.com/index/better-language-models/ — next-token language modeling.
- NumPy matrix multiplication documentation: https://numpy.org/doc/stable/reference/generated/numpy.matmul.html

All source/data in this lab are original teaching material. No third-party dataset or model weights are included.
