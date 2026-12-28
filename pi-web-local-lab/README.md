# Pi Web local demo (Knowledge Ninja)

This tiny project is an original synthetic example. Upstream project: https://github.com/agegr/pi-web
Tested Pi Web 0.26.1, Pi runtime 1.12.0, Node v24.24.0. Pi Web requires Node >=22.19.0.

## Start
1. Install Node.js >=22.19.0 from https://nodejs.org/en/download.
2. In this demo folder run `git init`, `git add price.py`, then `git -c user.name=Demo -c user.email=demo@example.invalid commit -m "Original demo"`.
3. Optionally configure your own model. For local llama.cpp, obtain a compatible GGUF model from an authorized model repository and start an installed `llama-server` locally:
```
llama-server -m /path/to/model.gguf --alias qwen-local -c 8192 --host 127.0.0.1 --port 38141 --jinja
```
4. Create a dedicated agent directory outside the demo Git repository. Copy models.example.json to models.json and settings.example.json to settings.json in that directory. The example uses a synthetic local API placeholder, not an authentic credential.
5. In a bash shell set `export PI_CODING_AGENT_DIR="/path/to/dedicated-agent-directory"` (PowerShell: `$env:PI_CODING_AGENT_DIR = "C:\\path\\to\\dedicated-agent-directory"`). Launch from this project folder:
```
npx @agegr/pi-web@0.26.1 --hostname 127.0.0.1 --port 30141
```
Official latest-version command: `npx @agegr/pi-web@latest`
6. Open http://127.0.0.1:30141 in your browser. Select the local model or configure an authorized provider. Keep the endpoint loopback-only. Never grant access to sensitive workspaces.

## Exercises
- Run `python price.py` (expected 360).
- Send: What is 120 multiplied by 3? Answer with just the number.
- Send: Read price.py using the read tool. Explain what the function does in one sentence. Do not edit files.
- Inspect whether a tool event actually occurs. The small model tested gave a generic answer without calling the read tool. Don't treat it as successful reasoning or verified file access.
- Inspect price.py in the browser's Files panel. Manually change the sample quantity from 3 to 4. Run `python price.py` (expected 480).
- Open changed-file/Git diff in Pi Web. Observe one insertion and one deletion.
- Select New session on an earlier message; observe the original chat remains and the prompt is prefilled.
- Run `python -m unittest test_price.py` for independent verification.

This project does not include vendor model binaries, dependencies, real credentials, or user data. Source repo and models may have separate licenses; use only authorized downloads. The direct live test was local, with no paid model calls.
