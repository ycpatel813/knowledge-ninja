from agent_os.lite import govern

cases = [
    ("read-only", ["lookup_order"], ["issue_refund"], "lookup_order", True),
    ("unknown tool", ["lookup_order"], [], "export_customer_data", False),
    ("conflicting rules", ["issue_refund"], ["issue_refund"], "issue_refund", False),
]

for name, allow, deny, action, expected in cases:
    policy = govern(allow=allow, deny=deny)
    actual = policy.is_allowed(action)
    assert actual == expected, name
    print(f"PASS | {name:<18} | {'ALLOW' if actual else 'DENY'}")

print("3/3 independent policy cases passed.")
