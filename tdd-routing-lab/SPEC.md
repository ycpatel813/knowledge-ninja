# Support ticket routing
Public interface: route(priority: str) -> str
- normal maps to general.
- urgent maps to on-call.
- anything else raises ValueError.
- Leading/trailing whitespace and letter case are normalized before routing.
The lab is intentionally pure, local and uses synthetic data only; queue integration, permissions and non-string input validation are outside this spec.
