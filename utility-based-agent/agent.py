"""Read-only utility-based delivery selector. All inputs fictional."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Warehouse:
    name: str
    stock: int
    eta_days: int
    shipping_cost: int
    reliability: float

WAREHOUSES = [
    Warehouse("A", 10, 2, 120, 0.96),
    Warehouse("B", 8, 1, 300, 0.97),
    Warehouse("C", 3, 1, 80, 0.99),
    Warehouse("D", 10, 4, 90, 0.98),
    Warehouse("E", 10, 1, 450, 0.99),
]
WEIGHTS = {
    "standard": (0.25, 0.50, 0.25),   # speed, cost, reliability
    "urgent": (0.70, 0.15, 0.15),
}

def reject_reason(w, quantity, deadline, budget):
    if w.stock < quantity:
        return "insufficient stock"
    if w.eta_days > deadline:
        return "misses deadline"
    if w.shipping_cost > budget:
        return "over budget"
    return None

def utility(w, deadline, budget, priority):
    speed = 1 - w.eta_days / deadline
    savings = 1 - w.shipping_cost / budget
    a, b, c = WEIGHTS[priority]
    return a * speed + b * savings + c * w.reliability

def choose_warehouse(quantity, deadline, budget, priority):
    if quantity <= 0 or deadline <= 0 or budget <= 0:
        raise ValueError("Quantity, deadline, budget must be positive.")
    ranked = []
    rejected = []
    for w in WAREHOUSES:
        reason = reject_reason(w, quantity, deadline, budget)
        if reason:
            rejected.append((w.name, reason))
        else:
            ranked.append((w.name, utility(w, deadline, budget, priority)))
    ranked.sort(key=lambda pair: (-pair[1], pair[0]))
    return (ranked[0][0] if ranked else None), ranked, rejected

def show(quantity, deadline, budget, priority):
    print(f"\n{priority.upper()}: {quantity} units, deadline {deadline} days, budget Rs {budget}")
    chosen, ranked, rejected = choose_warehouse(quantity, deadline, budget, priority)
    for name, reason in rejected:
        print(f"  {name}: REJECT — {reason}")
    for name, score in ranked:
        print(f"  {name}: utility = {score:.4f}")
    print("  SELECT:", chosen or "NONE — ask for review")
    return chosen

if __name__ == "__main__":
    assert show(5, 3, 400, "standard") == "A"
    assert show(5, 3, 400, "urgent") == "B"
    assert show(20, 3, 400, "urgent") is None
    try:
        choose_warehouse(5, 0, 400, "standard")
    except ValueError:
        print("\nInvalid input rejected.")
    else:
        raise AssertionError("Invalid deadline accepted")
    print("All 4 checks passed. No order was placed.")
