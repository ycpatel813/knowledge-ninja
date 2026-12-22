# MCP Python SDK 2.4 — Inventory Check

An original Knowledge Ninja tutorial. No LLM account, API key, real inventory, or database needed. The Python client launches a local subprocess and calls a read-only MCP tool over stdio. The MCP SDK 2.4 MethodMiddleware logs a tool name and measured elapsed time to stderr (not request arguments). The typed Pydantic response provides structured output. The tool validates positive quantities up to 100.

## Run on Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe client.py
```

## Run on macOS or Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python client.py
```

Python 3.11+ required by SDK 2.4; this demo was tested with Python 3.12.16 and MCP 2.4.0 in a Linux cloud computer. Use the newest compatible patch in production once tested. The upstream 2.4.1 release was announced Dec 21, 2026, but our package index did not yet offer 2.4.1. This tutorial is tested on 2.4.0 rather than pretending we ran 2.4.1. The typed middleware is provisional in the SDK design.

Expected: 3 of 12 available -> true; 8 of 4 available -> false; quantity zero -> validation error. The exact latency varies. All three checks assert expected behavior. This is a local demo, not an OAuth login demo or production authorization implementation. Never expose an unprotected MCP service to the internet.

## References
- https://github.com/modelcontextprotocol/python-sdk/releases
- https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/advanced/middleware.md
- https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/client/oauth.md
