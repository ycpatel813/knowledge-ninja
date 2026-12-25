"""Run deterministic MLflow GenAI evaluation without invoking a model."""
import mlflow
from mlflow.genai.scorers import scorer
from agent import order_agent

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("Knowledge Ninja - Agent Debug")

CASES = [
    {"inputs": {"question": "Status KN-104"},
     "expectations": {"expected_status": "SHIPPED"}},
    {"inputs": {"question": "Status kn-104"},
     "expectations": {"expected_status": "SHIPPED"}},
    {"inputs": {"question": "Status kn-105"},
     "expectations": {"expected_status": "PENDING"}},
]

def predict(question: str, fixed: bool) -> str:
    try:
        return order_agent(question, fixed=fixed)
    except KeyError:
        return "NOT_FOUND"

@scorer
def exact_status(outputs, expectations) -> bool:
    return outputs == expectations["expected_status"]

scores = {}
for fixed in [False, True]:
    version = "FIXED" if fixed else "ORIGINAL"
    result = mlflow.genai.evaluate(
        data=CASES,
        predict_fn=lambda question: predict(question, fixed),
        scorers=[exact_status],
    )
    mean = float(result.metrics["exact_status/mean"])
    scores[version] = mean
    print(f"{version}: {round(mean * len(CASES))}/{len(CASES)} correct ({mean:.1%})")

assert scores["ORIGINAL"] < 1.0
assert scores["FIXED"] == 1.0
print("PASS: fixed version meets every regression case")
