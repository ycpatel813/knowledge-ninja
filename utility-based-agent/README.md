# Utility-based AI Agent — Warehouse Selection

An original Knowledge Ninja example. Python standard library only; no model, account, network, or API key required. Run `python agent.py` (or `python3 agent.py` on Linux/macOS, `py agent.py` on Windows).

A utility-based agent ranks available actions by a numerical preference function. Before ranking, this agent rejects actions that violate hard constraints: quantity, delivery deadline, shipping budget. Its simple deterministic multi-criteria scoring uses selected weights for speed, savings, and estimated reliability, each on a 0–1 scale. The weights are fictional business preferences, not learned model weights or a calibrated probability model. A standard order selects warehouse A, an urgent one selects B, and a request with no eligible warehouse returns None. It never places an order. In a probabilistic setting with uncertain outcomes, expected utility uses the probability-weighted utilities of possible outcomes; this example scores the stated attributes directly rather than simulating uncertainty.

Inputs: five fictional warehouses, request for 5 units, deadline 3 days, budget Rs 400. The script prints measured calculations and asserts the selected results, plus no candidate and invalid input. Run it and change the preference weights or sample warehouse data to see how decisions change. This is a one-step educational example, not a production logistics system.

References:
- David L. Poole and Alan K. Mackworth, Artificial Intelligence: Foundations of Computational Agents, 3rd ed. (2023), [Preferences and Utility](https://artint.info/3e/html/ArtInt3e.Ch12.S1.html) and [One-Off Decisions](https://artint.info/3e/html/ArtInt3e.Ch12.S2.html).
- Stuart Russell and Peter Norvig, Artificial Intelligence: A Modern Approach, [Intelligent Agents chapter](https://people.eecs.berkeley.edu/~russell/aima1e/chapter02.pdf).
