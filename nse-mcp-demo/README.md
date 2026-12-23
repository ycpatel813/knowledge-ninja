# NSE MCP: Practical learning lab (Knowledge Ninja)

This independent educational demo is not affiliated with the National Stock Exchange. It does not provide prices, signals, recommendations, or trading functionality. Read [NSE's official MCP guidance and usage restrictions](https://www.nseindia.in/nse-mcp). NSE market data must not be commercially exploited without applicable rights. The local sample results are fictional; they are not NSE records.

## Setup
Python 3.12 was used; use a fresh environment.
Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe discover.py
.\.venv\Scripts\python.exe demo.py
```
Linux/macOS:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python discover.py
.venv/bin/python demo.py
```

## What you see
- discover.py initializes each official remote MCP session and lists tools; no market records are requested. Tool counts/schemas may change; check the actual output. Network access is required for this script. It reports per-server failures.
- demo.py starts market_server.py as a local subprocess and makes actual MCP tool calls over stdio, using fictional data only. It verifies the source label, prints the percentage change for DEMO-A and DEMO-B and handles an unknown symbol.
- No model/API keys are required to run either Python script. For a compatible AI assistant, refer to the official NSE setup guide for connector support and plan requirements. Use it for private learning under the applicable terms.

## Example output (actual local test)
```
Connected to LOCAL fictional market server
Tools: ['sample_history']
DEMO-A: [100, 104, 102, 105]; change +5.00%
DEMO-B: [200, 198, 201, 196]; change -2.00%
PASS: unknown symbol handled; no fabricated result
```

The local data was authored for this demo. It is not suitable for investing.

## Verified remote discovery (23 December 2026)
The test successfully initialized both remote sessions. The first page returned 25 Bhavcopy tools and 18 CM Market tools. These counts are observations, not a version guarantee. The actual schema for the history tool required a symbol, months (integer up to 3), and endDate; the quote tool required symbol. The tutorial illustrates the request format without executing either market-data call. Always rely on the current discovery output.

## Video walkthroughs
- Full practical tutorial (Hindi): https://youtu.be/I3fSPRUe_sA
- Short: https://youtube.com/shorts/zNzDMI1AMlU
