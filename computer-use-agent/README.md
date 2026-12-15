# A read-only computer-use agent in Python

This independent Knowledge_Ninja demo pairs Playwright with two narrowly scoped functions. It does not implement OpenAI Skydive. The browser loads the real example.com home page through a certificate-validating Python HTTPS handler. It blocks redirects and unrelated requests.

## Setup

Use Python 3.11+ in a virtual environment with outbound HTTPS access.

```sh
python -m pip install -r requirements.txt
playwright install chromium
python basic.py
python agent.py
python -m unittest -v
```

Both scripts should print `Example Domain`. The default agent follows scripted model calls. Tests exercise the real SDK against simulated responses and use a live page. No API key is required for these commands.

## Optional paid run

Set OPENAI_API_KEY through your secret manager or a hidden terminal prompt. In Bash:

```bash
read -rs -p 'OpenAI API key: ' OPENAI_API_KEY
export OPENAI_API_KEY
python agent.py --live
unset OPENAI_API_KEY
```

Confirm the live call only if you accept billing. Requires access to [GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra). The Responses API receives the fixed goal and tool definitions. Python validates the requested call, executes it, then returns an observation with its call ID. A mismatched answer stops the run. Live inference was not tested in the recording environment.

## Limits

Only the exact approved URL and action sequence are allowed. JavaScript, service workers, downloads and arbitrary tool execution are disabled. The title is pinned to a known value so a changed page fails closed. Only structured results reach the model. Never pass page instructions into a privileged prompt. The four-turn cap and individual request timeouts do not constitute a total deadline. This demonstration has no purchase, upload, login or messaging tools. Require separate human approval bound to the exact action before adding sensitive operations. Use an isolated browser and network controls in production.
