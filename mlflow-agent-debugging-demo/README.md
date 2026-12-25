# MLflow 3.19.0: Debug and regression-test an agent

A deterministic order lookup with two **fictional** orders. No provider key or paid LLM calls are needed. Python 3.12 was tested on Linux with MLflow 3.19.0. The agent is a small deterministic example, not a deployed LLM.

## Windows (PowerShell)

From this directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
.\.venv\Scripts\python.exe regression.py
.\.venv\Scripts\mlflow.exe server --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000
```

## Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
python regression.py
mlflow server --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000
```

Open http://127.0.0.1:5000 on the same computer, select the **Knowledge Ninja - Agent Debug** experiment, and inspect Traces and Evaluation runs. The SQLite database is created automatically. Use a new project folder for a clean database; repeated executions append traces and eval runs. Local server UI is an optional inspection step.

## What is demonstrated

- `agent.py`: instrument parent AGENT and child TOOL spans with the `@mlflow.trace` decorator.
- `demo.py`: deliberately fail a lowercase order ID, search for the ERROR trace, inspect the actual tool inputs, normalize the ID, run again, and inspect the successful trace.
- `regression.py`: three synthetic inputs with expected statuses, an exact-match custom code-based scorer, actual MLflow GenAI evaluation, and assertions. Original is 1/3; fixed is 3/3. These are three examples, not production quality estimates.
- `demo.py` searches for the most recent traces with the matching status; trace IDs vary on each run.

The MLflow 3.19 release adds workflows for investigating issues, finding traces, and building evaluation datasets from traces and playground prompts. The demonstrated decorators and scorer are verified on 3.19.0, but are not claimed to be new features in 3.19.0. The experimental model-driven issue detection needs a configured model, SQL store and background jobs for self-hosted execution; that is outside this no-model lab.

Sources:
- https://github.com/mlflow/mlflow/releases/tag/v3.19.0
- https://mlflow.org/docs/latest/genai/tracing/search-traces/
- https://mlflow.org/docs/latest/genai/eval-monitor/scorers/custom/
- https://mlflow.org/docs/latest/genai/eval-monitor/regression-testing
