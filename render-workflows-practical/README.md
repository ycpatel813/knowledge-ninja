# Render Workflows: Local Python durable execution demo

Requires Python 3.11+ and Render CLI 2.46.0+; tested with SDK 1.17.0 and CLI 2.46.1 inside WSL Ubuntu. No API key, account credentials, external LLM, or paid deployment required. Use a fresh demo directory, as the marker file simulates one transient failure. For a repeated demonstration, create another empty directory and copy only main.py and requirements.txt.

Install dependencies into a virtual environment:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
render workflows dev -- python main.py
```

In another terminal (same active local server):

```sh
render workflows flows list -o text --local
render workflows tasks runs start editorial_flow -o text --input='["Durable Execution"]' --local
```

Observe logs in the dev server terminal. In the tested local run, research completed; draft raised an intentional RuntimeError then retried successfully; after a 5-second pause, review completed with approved=true and the flow completed. The earlier completed steps didn't run again after the pause. The review result is deliberately simulated, not evidence of a human approving.

A documented status command is `render workflows tasks runs list --local --task editorial_flow -o text`. Our attempt using the positional task name alongside --local was rejected by CLI parsing; the run itself completed in the server log.

The signal_flow shows the SDK signal API; no actual cloud signal delivery or hosted deployment was tested. SDK 1.17.0's own 17 signal tests passed in the cloud test environment using mocked transport. The local server stores results in memory, lost at shutdown.

Official sources:
- https://render.com/changelog/render-workflows-now-generally-available
- https://render.com/docs/workflows
- https://render.com/docs/workflows-local-development
- https://render.com/docs/workflows-sdk-python

Keep external side effects idempotent, avoid putting secrets in run arguments/results, use least privilege, and enforce retry, timeout and spend limits. Cloud compute billing and retention billing are separate.
