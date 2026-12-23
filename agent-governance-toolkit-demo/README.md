# Guard AI agent tools with Microsoft Agent Governance Toolkit

This original, offline demonstration uses the AGT Core 5.0.0 preview package and its lightweight policy gate. It uses deterministic sample tool requests, not an LLM or a real payment service.

## Run

Python 3.12 was tested. In macOS/Linux:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
```

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
```

The package may print a deprecation warning for the legacy import namespace even with the consolidated core package. The demonstrated API was verified on the pinned release.

The demo applies the allowlist/denylist before dispatch. Lookup is allowed, refund and unknown data export are blocked, and the fictional refund value remains zero. The audit trail is in memory. Real applications need authenticated identities, validated arguments, authorization at the data/service boundary, durable logs, and isolation where appropriate; this is not an OS sandbox or a complete security solution.

Official project: https://github.com/microsoft/agent-governance-toolkit
Official release information: https://github.com/microsoft/agent-governance-toolkit/releases

## Run regression tests

```sh
python test_policy.py
```

The tests verify a read-only action, an unlisted action and a deliberate allow/deny conflict. All three passed using the pinned package.
