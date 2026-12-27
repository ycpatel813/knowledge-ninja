# OR-Tools delivery route demo
Original fictional Manhattan grid, single van, seven stops. No real address, maps, API keys or fees.
## Run
```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install ortools==9.15.6755
python route_demo.py
```
Tested Python 3.12 and OR-Tools 9.15.6755. Output: baseline 72 grid units, optimized 28, 61.1% less, exhaustive optimum 28. The exact route can vary in a tie. The brute force check is suitable only for this small fixture. Actual road travel estimates require real data; not a fuel savings estimate. See result.json.
Official: https://github.com/google/or-tools
Docs: https://developers.google.com/optimization/routing/tsp
