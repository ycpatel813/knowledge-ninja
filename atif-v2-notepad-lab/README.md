# Knowledge Ninja — ATIF 2.0 practical: notepad agent trace

This is an original, deterministic scripted demonstration, not a live LLM run.
It really reads a local synthetic file and encounters a deliberate missing-file failure.
No accounts, API keys, or paid APIs are used. The SDK is Apache-2.0 licensed upstream.

## Run locally

Python 3.12+ is needed. Clone the official SDK and pin its source:

```sh
git clone https://github.com/harbor-framework/atif.git atif-sdk
git -C atif-sdk checkout 19b2ecc0050fa49dcf5921daf2f50cd1877b493c
python -m venv .venv
. .venv/bin/activate
python -m pip install 'pydantic>=2.14.0'
PYTHONPATH=atif-sdk/sdks/python/src python run_demo.py
```

Upstream declares Pydantic >=2.14.0; the recorded practical used the available
Pydantic 2.13.4 with the pinned source directly, and the specific tests passed.
If that newer dependency is unavailable, the tested environment can be reproduced
with `python -m pip install 'pydantic==2.13.4'` instead. This is not a claim of
general upstream support for that older dependency. No third-party SDK source is
embedded in this ZIP.

The script writes and validates the streaming file, consolidates and hydrates it,
validates the final trajectory, reads back action outputs, and deliberately changes
step_id 2 to 99 in a separate copy to exercise the real validator. The test
transcript and generated JSONL files are included. Only synthetic demo data is
present. The invalid trace is intentionally invalid; never use it in production.

## Sources

- https://atif.harborframework.com/spec/v2.0 (released 18 Dec 2026)
- https://atif.harborframework.com/guides/quickstart
- https://github.com/harbor-framework/atif/tree/19b2ecc0050fa49dcf5921daf2f50cd1877b493c
- https://opensource.googleblog.com/2026/12/one-open-format-for-ai-agent-trajectories-why-were-building-atif-v2-0-with-harbor.html

ATIF validation checks the format and consistency rules, not whether an agent is safe
or its answers are correct. Redact sensitive data before storing production traces.
