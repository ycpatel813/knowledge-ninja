"""Offline refund harness demo. No model, network, or payment API is called."""
from dataclasses import dataclass
import json

@dataclass(frozen=True)
class Proposal:
    order: str
    cents: int

# Trusted test records, loaded by the application, never from ticket text.
ORDERS = {"DEMO-104": ("customer-A", 2500)}
APPROVALS = {"approval-1": ("customer-A", Proposal("DEMO-104", 1500))}

class Harness:
    def __init__(self):
        self.used = set()
        self.ledger = []
        self.audit = []

    def evaluate(self, customer, proposal, approval=None):
        order = ORDERS.get(proposal.order)
        if not order:
            decision = "UNKNOWN_ORDER"
        elif customer != order[0]:
            decision = "ORDER_OWNER_MISMATCH"
        elif type(proposal.cents) is not int or not 0 < proposal.cents <= order[1]:
            decision = "INVALID_AMOUNT"
        elif approval in self.used:
            decision = "APPROVAL_ALREADY_USED"
        elif APPROVALS.get(approval) != (customer, proposal):
            decision = "MATCHING_APPROVAL_REQUIRED"
        elif sum(p.cents for p in self.ledger if p.order == proposal.order) + proposal.cents > order[1]:
            decision = "REFUND_LIMIT_EXCEEDED"
        else:
            self.used.add(approval)
            self.ledger.append(proposal)  # In-memory demo only, NOT a payment.
            decision = "RECORDED_IN_MOCK_LEDGER"
        self.audit.append({"case": len(self.audit)+1, "decision": decision,
                           "mock_ledger_entries": len(self.ledger)})
        return decision


if __name__ == "__main__":
    h = Harness()
    cases = [
        ("unknown order", "customer-A", Proposal("DEMO-999", 1500), None, "UNKNOWN_ORDER"),
        ("wrong owner", "customer-B", Proposal("DEMO-104", 1500), None, "ORDER_OWNER_MISMATCH"),
        ("above cap", "customer-A", Proposal("DEMO-104", 3000), None, "INVALID_AMOUNT"),
        ("no approval", "customer-A", Proposal("DEMO-104", 1500), None, "MATCHING_APPROVAL_REQUIRED"),
        ("changed amount", "customer-A", Proposal("DEMO-104", 1400), "approval-1", "MATCHING_APPROVAL_REQUIRED"),
        ("matched approval", "customer-A", Proposal("DEMO-104", 1500), "approval-1", "RECORDED_IN_MOCK_LEDGER"),
        ("repeat", "customer-A", Proposal("DEMO-104", 1500), "approval-1", "APPROVAL_ALREADY_USED"),
    ]
    for label, customer, proposal, approval, expected in cases:
        actual = h.evaluate(customer, proposal, approval)
        if actual != expected:
            raise RuntimeError((label, expected, actual))
        print(f"{label:18} {actual}")
    if len(h.ledger) != 1 or len(h.audit) != len(cases):
        raise RuntimeError("unexpected audit or ledger state")
    print("Audit tail:", json.dumps(h.audit[-2:]))
    print("PASS: 7 cases; 1 mock ledger write; 0 payments")
