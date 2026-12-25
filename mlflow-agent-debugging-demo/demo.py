"""Trace an intentional failure and show the verified fix."""
import mlflow
from agent import order_agent

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("Knowledge Ninja - Agent Debug")
print("MLflow version:", mlflow.__version__)

print("\nCASE 1: Original agent")
try:
    order_agent("Status kn-104")
except KeyError as exc:
    print("Observed failure:", type(exc).__name__, exc)
mlflow.flush_trace_async_logging()
errors = mlflow.search_traces(
    filter_string="trace.status = 'ERROR'", return_type="list",
)
failed = errors[0]
print("Trace status:", failed.info.state)
print("Trace ID:", failed.info.trace_id)
for span in failed.data.spans:
    print(f"  {span.name}: {span.status.status_code}")
    if span.name == "lookup_order":
        print("  Tool inputs:", span.inputs)

print("\nCASE 2: Fixed agent")
print("Result:", order_agent("Status kn-104", fixed=True))
mlflow.flush_trace_async_logging()
successful = mlflow.search_traces(
    filter_string="trace.status = 'OK'", return_type="list",
)
fixed = successful[0]
print("Trace status:", fixed.info.state)
print("Trace ID:", fixed.info.trace_id)
for span in fixed.data.spans:
    print(f"  {span.name}: {span.status.status_code}")
