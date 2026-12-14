# One-agent harness learning lab

This dependency-light TypeScript project teaches the core parts of an agent harness: one agent, a model boundary, tools, a bounded execution loop, structured tracing, and evaluation.

## Real-world example: customer-support agent

Imagine an e-commerce support agent. A customer says:

> “Where is my order, and can I cancel it?”

The LLM should not directly access the database or cancel an order. The harness controls the workflow:

```text
Customer message
      |
      v
Model proposes: get_order_status(orderId)
      |
      v
Harness checks: is this tool registered and is the input valid?
      |
      v
Tool returns: “Out for delivery”
      |
      v
Model writes a response or proposes cancel_order(orderId)
      |
      v
Harness requires approval because cancellation changes business data
```

In this project, `calculator` and `remember` are safe toy versions of real tools such as `get_order_status`, `search_faq`, or `create_refund`. `OneAgentHarness` owns the production controls: which tools exist, how many steps are allowed, what happened during the run, and whether the answer passes evaluation.

The separation is the main lesson:

- The model decides what it wants to do.
- The harness decides what it is allowed to do.
- Tools perform narrowly scoped actions.
- Traces make the run debuggable.
- Evaluations tell you whether the behavior is acceptable.

## Run it

```bash
npm install
npm run build
npm start
npm start -- "calculate 7 * 8"
npm start -- "remember: agents need guardrails"
```

The deterministic `DemoModel` needs no API key. Use `npm run check` for type-checking.

To explicitly run without Runware, set `AGENT_MODEL=demo` in `.env`. This is useful for local evaluation and never spends API credits.

## Coding agent with Runware

When `RUNWARE_API_KEY` is present, the harness uses Runware's OpenAI-compatible chat API and the low-cost `minimax:m3@0` model by default. The model can inspect and modify only the directory set by `HARNESS_WORKSPACE`.

Create a `.env` file by copying `.env.example`; the harness loads it automatically. Existing shell environment variables take priority over `.env` values.

### Runware response cache

Runware response caching is enabled by default. Identical model requests are served from `.cache/runware-responses.json` until the TTL expires, so repeated tests do not spend credits.

```env
RUNWARE_CACHE=true
RUNWARE_CACHE_TTL_MS=604800000
RUNWARE_CACHE_FILE=.cache/runware-responses.json
```

To force a fresh API request, set `RUNWARE_CACHE=false`. The cache is local, ignored by git, and cache failures never stop an agent run.

Tool output is truncated before it is returned to the model, protecting context size and cost.
Configure `HARNESS_MAX_TOOL_OUTPUT_CHARS` (default `12000`). Runware calls have a timeout and retry
transient server failures using `RUNWARE_TIMEOUT_MS` and `RUNWARE_MAX_RETRIES`.

PowerShell setup:

```powershell
$env:RUNWARE_API_KEY = "your-runware-key"
$env:HARNESS_WORKSPACE = "."
$env:RUNWARE_MODEL = "alibaba:qwen@4-flash" # optional
npm start -- "Inspect the TypeScript harness, find the main agent loop, and explain one improvement"
```

The coding tools are deliberately narrow: `list_files`, `read_file`, `search_text`, `write_file`, and `run_tests`. For a production coding agent, add human approval before `write_file`, a patch/diff workflow, command allow-lists, and audit logging.

## Browser harness

The browser harness uses Playwright and is enabled explicitly through `.env`:

```env
BROWSER_HARNESS=true
BROWSER_HEADLESS=true
BROWSER_ALLOWED_DOMAINS=example.com,localhost
```

Install the browser runtime once:

```bash
npx playwright install chromium
```

Then run a browser task with Runware enabled:

```bash
npm run build
npm start -- "Open https://example.com, read the page, and summarize it"
```

Available browser tools are `browser_open`, `browser_snapshot`, `browser_click`, `browser_type`, and `browser_close`. Keep `BROWSER_ALLOWED_DOMAINS` limited to sites you intend the agent to access.

## What to study

1. `src/types.ts` defines the contracts between model, tools, messages, and runs.
2. `src/agent.ts` is the harness: it owns state, calls the model, dispatches only registered tools, enforces a step limit, and records failures.
3. `src/model.ts` is the model adapter boundary. Replace `DemoModel` with an LLM adapter.
4. `src/tools.ts` shows capability isolation.
5. `src/trace.ts` makes execution observable.
6. `src/evaluate.ts` is the starting point for regression tests and quality gates.

## Exercises

- Add retries, timeouts, latency, cost, and token metrics.
- Add approval gates for risky tools.
- Add persistent memory outside the current run.
- Add adversarial evals for prompt injection, malformed tool input, and step limits.
- Add a real model adapter using environment variables, never hard-coded secrets.

The key idea: the model proposes actions, but the harness owns execution policy, capabilities, state, observability, and evaluation.

## Evaluation and safety harness

Run the deterministic evaluation suite with:

```bash
npm run eval
```

The suite checks answer quality, allowed tools, maximum steps, failure events, and a simple untrusted-instruction case. It uses `DemoModel`, so it does not call Runware or spend credits. Add new cases in `src/eval-runner.ts` whenever you add a tool or behavior.

## Multi-agent harness

Run the coordinator workflow with:

```bash
npm run multi -- "Design a safe workflow for changing a production configuration"
```

The coordinator delegates to three focused agents:

1. `planner` breaks the goal into steps and risks.
2. `researcher` gathers context and separates evidence from assumptions.
3. `reviewer` checks completeness, unsupported claims, and safety.

This is intentionally sequential so you can see the hand-off data. In a production system, add per-agent permissions, budgets, retries, parallel execution where safe, and a final human approval gate for consequential actions.
