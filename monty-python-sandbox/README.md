# Run AI Python safely with Monty — a local practical lab

A fictional cart calculation demonstrates Monty 1.7.0 worker sessions, explicit input values, an allowed host shipping tool, an in-memory filesystem, an unexposed synthetic host file, and a per-feed duration limit. All code is original. No live LLM or API credentials are needed. The demo uses prewritten representative Python code to exercise the runtime; it does not claim an AI model generated the snippets live.

## Setup

Python 3.11 or newer; tested on Linux with Python 3.12.16.

Linux/macOS:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
python approval_demo.py
```

Windows PowerShell (tested commands on Linux only; not a Windows run):
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe approval_demo.py
```

The host-only file is a temporary synthetic file created and removed by the example. Nothing reads any real sensitive files. Results show that this explicit virtual filesystem cannot see the host-only file; they are not a formal security audit or guarantee. Duration measurements vary. Never expose arbitrary powerful host functions; validate inputs, use narrow OS access, explicit resource limits, dependency updates, and process isolation appropriate to your threat model. Monty supports a subset of Python, not all CPython packages. 

Official project: https://github.com/pydantic/monty
Official package: https://pypi.org/project/pydantic-monty/
Official docs: https://github.com/pydantic/monty/tree/main/docs

Bonus: `approval_demo.py` uses `feed_start` to inspect the pending host function request and then resumes with either an approved return value or a PermissionError. The policy is deliberately local and deterministic; no interactive user approval or live model is simulated as real.
