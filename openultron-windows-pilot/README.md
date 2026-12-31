# Knowledge Ninja — OpenUltron Windows Practical

Official project: https://github.com/codeWithNitish01/OpenUltron
Official guide: https://codewithnitish01.github.io/OpenUltron/getting-started/voice-assistant/

Verified on Windows: source commit 881ddba, Python 3.13.17, uv 0.14.0 (31 Dec 2026).
70 locked server + browser dependencies installed. 75 upstream Pilot unit tests passed in 2.20s.
This exercise uses fixed, scripted model replies with the actual Pilot executor, Windows UI Automation controls, typed values and verified result 42. It does NOT benchmark a local model or live microphone/voice inference.

## Reproduce in a disposable lab only

Install uv and supported Python (3.11–3.13). Use fresh folders; never point OPENJARVIS_HOME at normal assistant state or the source repo. Review the source before running.

    git clone https://github.com/codeWithNitish01/OpenUltron.git
    cd OpenUltron
    git checkout 881ddba
    uv sync --locked --extra server --extra browser --no-dev
    uv pip install pillow pytest
    $env:OPENJARVIS_HOME = "C:\path\to\fresh-demo-state"
    uv run ultron init --engine ollama --no-download --no-analytics --force

Do not carry existing provider credentials into this lab. Start DemoCalculator.ps1 in a separate PowerShell window, then run pilot_demo.py using OpenUltron's virtual environment. Keep the synthetic window visible and avoid moving your mouse during the short test.

    .\.venv\Scripts\python.exe C:\path\to\pilot_demo.py
    .\.venv\Scripts\python.exe -m pytest tests/test_pilot_mode.py -q -p no:cacheprovider

The guarded integration exercise only reads the synthetic calculator, types 12 and 30 and clicks Add. Unit tests mock controls; the separate calculator exercise uses real UIA. Close the synthetic calculator afterward. Keep server binds at 127.0.0.1.
Refer to the official guide for full voice extras, HUD, and configuring a local inference engine. No full autonomous LLM inference was verified in this lab.

OpenUltron is Apache-2.0 licensed. This ZIP contains our own demo harness and synthetic test app, plus sanitized test evidence.
