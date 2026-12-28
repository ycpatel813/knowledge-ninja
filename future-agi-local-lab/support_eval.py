"""Original deterministic order-status agent with local trace and Future AGI evaluators."""
from importlib.metadata import version
from pathlib import Path
import json
import argparse
from fi.alk.evals import evaluate
from fi_instrumentation import register
from fi_instrumentation.fi_types import ProjectType
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.sdk.trace.sampling import ALWAYS_ON

ORDERS = {"A100": "Shipped", "B200": "Processing"}
CASES = [("A100", "Shipped"), ("B200", "Processing"), ("Z999", "Not found")]

def agent(order_id, fixed, tracer):
    with tracer.start_as_current_span("support_agent") as run:
        run.set_attribute("order.id", order_id)
        with tracer.start_as_current_span("lookup_order") as tool:
            status = ORDERS.get(order_id)
            tool.set_attribute("lookup.found", status is not None)
        # V1 has a deliberate bug: claims a missing order has shipped.
        answer = status or ("Not found" if fixed else "Shipped")
        return answer

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", choices=["v1", "v2"], required=True)
    args = parser.parse_args()
    output = Path("artifacts")
    output.mkdir(exist_ok=True)
    exporter = InMemorySpanExporter()
    provider = register(project_name="kn-support-demo", project_type=ProjectType.OBSERVE,
                        span_exporter=exporter, batch=False, verbose=False, sampler=ALWAYS_ON)
    tracer = provider.get_tracer("support_lab")
    results = []
    print("Future AGI Agent Learning Kit", version("agent-learning-kit"))
    print("traceAI", version("fi-instrumentation-otel"))
    print("OpenTelemetry SDK", version("opentelemetry-sdk"))
    print("Local evaluation:", args.version)
    for case, expected in CASES:
        with tracer.start_as_current_span("eval_case") as root:
            reply = agent(case, args.version == "v2", tracer)
            result = evaluate("equals", output=reply, expected_output=expected)
            root.set_attribute("eval.passed", bool(result.passed))
            root.set_attribute("eval.score", float(result.score))
            results.append({"order": case, "expected": expected, "actual": reply,
                            "passed": bool(result.passed), "score": float(result.score)})
        print(f"{case} | expected={expected} | actual={reply} | {'PASS' if result.passed else 'FAIL'}")
    spans = exporter.get_finished_spans()
    roots = [s for s in spans if s.name == "eval_case"]
    assert len(spans) == 9 and len(roots) == 3
    for root in roots:
        children = [s for s in spans if s.parent and s.parent.span_id == root.context.span_id]
        assert len(children) == 1 and children[0].name == "support_agent"
        grandchildren = [s for s in spans if s.parent and s.parent.span_id == children[0].context.span_id]
        assert len(grandchildren) == 1 and grandchildren[0].name == "lookup_order"
    (output / f"{args.version}_traces.json").write_text(json.dumps([json.loads(s.to_json()) for s in spans], indent=2))
    (output / f"{args.version}_evals.json").write_text(json.dumps(results, indent=2))
    passed = sum(r["passed"] for r in results)
    print(f"RESULT: {passed}/{len(CASES)} passed")
    print(f"TRACE: {len(spans)} spans, {len(roots)} complete linked trace trees")
    provider.shutdown()
    return 0 if passed == len(CASES) else 1

if __name__ == "__main__":
    raise SystemExit(main())
