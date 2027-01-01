# Human-in-the-Loop in AI Agents — Offline Python Lab

This local lab simulates an agent proposal for a public status update. It uses the Python standard library only. **Nothing is sent externally**: the effect is an insert into a temporary SQLite mock outbox. Reviewer identity and clock values are test fixtures. The program is not a production security boundary.

## Run
```sh
python hitl.py
```

Nine scenarios cover pause, persistence across connections, approval and duplicate resume, rejection, edit/re-approval, expiry, untrusted reviewer and delayed resume. Assertions verify results. The printed audit trail shows the proposal, authorization and mock effect.

- Request ID binds the decision to an action.
- Version binds approval to the reviewed payload.
- Edit returns to PENDING and requires a new review.
- Expiry fails closed even after a prior approval.
- SQLite BEGIN IMMEDIATE serializes mutation; mock delivery and completion are atomic; a unique outbox primary key prevents duplicates.
- The reviewer string is only a test fixture, not authentication. Use a server-controlled identity and role checks in production.
- A local transaction cannot guarantee exactly-once execution of a real remote API. Use downstream idempotency tokens, transactional outbox processing, reconciliation, bounded retries, and observability. Do not expose approval state to the model as writable authorization data.

## Primary sources
- OpenAI Agents SDK: https://openai.github.io/openai-agents-python/human_in_the_loop/
- LangChain middleware: https://docs.langchain.com/oss/python/langchain/middleware/built-in#human-in-the-loop
- AWS Well-Architected idempotency: https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html

