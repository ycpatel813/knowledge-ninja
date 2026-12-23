from agent_os.lite import govern
from importlib.metadata import version

# Fictional order data. No real payments or customer records.
order = {"id": "KN-104", "status": "shipped", "refund": 0}

def lookup_order():
    return f"{order['id']} | {order['status']}"

def issue_refund():
    order["refund"] = 500
    return "Sample refund recorded"

tools = {"lookup_order": lookup_order, "issue_refund": issue_refund}

# Application-level guard, before the tool runs.
guard = govern(allow=["lookup_order"], deny=["issue_refund"])

def dispatch(action):
    decision = guard.evaluate(action)
    print(f"REQUEST: {action}")
    if not decision.allowed:
        print(f"  DENIED: {decision.reason}")
        return
    print(f"  ALLOWED: {tools[action]()}")

if __name__ == "__main__":
    print("AGT Core version:", version("agent-governance-toolkit-core"))
    print("Demo: support agent | fictional order KN-104")
    for action in ("lookup_order", "issue_refund", "export_customer_data"):
        dispatch(action)

    print("\nAUDIT TRAIL")
    for event in guard.audit_trail:
        print(event.action, "ALLOW" if event.allowed else "DENY")
    print("Total decisions:", guard.stats["total"])
    assert order["refund"] == 0
    assert [d.allowed for d in guard.audit_trail] == [True, False, False]
    print("Refund remains:", order["refund"])
    print("PASS: allowed lookup; both disallowed calls blocked.")
