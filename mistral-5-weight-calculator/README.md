# Mistral 5 Nano vs Flash: Weight Calculator

The dependency-free Python calculator shown in the Knowledge Ninja video. It estimates the **raw weight size** for both Mistral 5 previews. It does not download, load, run, or benchmark either model.

## Run it

Requires Python 3. No external packages, keys, model downloads, or GPU.

```sh
git clone https://github.com/ycpatel813/knowledge-ninja.git
cd knowledge-ninja/mistral-5-weight-calculator
python mistral5_weights.py --bits 4
python mistral5_weights.py --bits 8
```

If your shell uses `python3`, use that instead. On Windows, `py -3 mistral5_weights.py --bits 4` also works with the Python launcher. Alternatively, download just [the Python file](mistral5_weights.py) and run it from its folder.

| Model | Total parameters | Active parameters | Ideal raw weights at 4 bits | Ideal raw weights at 8 bits |
| --- | ---: | ---: | ---: | ---: |
| Mistral 5 Nano | 95.2B | 6.7B | 47.60 GB | 95.20 GB |
| Mistral 5 Flash | 422.1B | 24.1B | 211.05 GB | 422.10 GB |

GB is decimal. The formula is total parameters × bits per weight ÷ 8. This is an idealized fixed-bit estimate, not a model file size, a claim of quantization support, a minimum GPU spec, or measured VRAM. Actual setups also need quantization metadata, KV cache, and runtime buffers. Use the model card and the serving framework to size an actual deployment.

## Try a small comparison in your own app

Save a few fictional tickets and expected outputs. Use the same inputs and comparable settings on both models. Measure exact field matches, latency, and cost per correct response. Include missing IDs and ambiguous cases; decide whether ambiguous cases require review before you score them. Don't send production customer data to a provider for a trial.

```text
Classify this ticket as billing, delivery, or returns. Return only a JSON
object with "category" and "order_id". Copy the order ID exactly. If it
is missing, use null.

Ticket: Order KN-1042 arrived late.
```

Expected: `{"category":"delivery","order_id":"KN-1042"}`. Also try “Please refund order KN-1043” (returns, KN-1043) and “I was charged twice” (billing, null).

## Official sources

- [Mistral 5 launch](https://mistral.ai/news/mistral-5/)
- [Nano model documentation](https://docs.mistral.ai/models/mistral-5-nano) and [model card](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview)
- [Flash model documentation](https://docs.mistral.ai/models/mistral-5-flash) and [model card and license](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview)

Read the model license and hosting terms before deploying either preview.
