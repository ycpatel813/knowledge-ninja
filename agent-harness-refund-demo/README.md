# Agent Harness: Refund Approval Demo

A small, defensive Python demo from Knowledge Ninja. A proposal is **not** authorization. The harness checks a trusted order record and separately issued approval before writing anything.

[Watch the full Knowledge Ninja practical](https://youtu.be/3A2WmRzbGcM).

## Run locally

The demo runs on Python 3.9+ with no packages, API keys, or model downloads.

**With Git:** open a terminal and run:

```sh
git clone https://github.com/ycpatel813/knowledge-ninja.git
cd knowledge-ninja/agent-harness-refund-demo
python refund_harness_demo.py
```

**Without Git:** open [refund_harness_demo.py](./refund_harness_demo.py) on GitHub, use **Download raw file** to save it, then open a terminal in the folder where you saved it and run `python refund_harness_demo.py`.

If your system uses a different command, try `python3 refund_harness_demo.py` on macOS or Linux, or `py -3 refund_harness_demo.py` on Windows.

Expected: 7 passing cases, 1 write to an in-memory mock ledger, 0 payments. No live model is called. Fixed proposals stand in for untrusted model outputs; the policy and audit results are from the actual run.

| Case | Expected decision |
|---|---|
| Unknown order | Block |
| Wrong customer | Block |
| Amount above order total | Block |
| No approval | Block |
| Amount altered after approval | Block |
| Matching approval | Record in mock ledger |
| Approval reused | Block |

## Production checklist

- Derive the customer from the authenticated session, not the ticket or the model.
- Validate proposals against an explicit schema. Treat tool arguments as untrusted.
- Verify an authorized approver; bind approval to the exact action, customer, order, amount and currency. Set an expiration.
- Enforce the remaining order limit and consume the approval in an atomic database operation. Use a durable idempotency key and payment-provider reconciliation when an external call is involved.
- Keep the model away from payment credentials. Audit allow and deny decisions without storing sensitive ticket text.

This single-process teaching example uses dummy approval records and no payment integrations. It is not production payment code.
