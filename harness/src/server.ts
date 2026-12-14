import { createServer } from "node:http";
import { loadEnv } from "./config.js";
import { OneAgentHarness } from "./agent.js";
import { DemoModel } from "./model.js";
import { MultiAgentHarness } from "./multi-agent.js";
import { RunwareModel } from "./runware-model.js";
import { tools } from "./tools.js";

loadEnv();

const port = Number(process.env.PORT ?? 8090);
const useRunware = process.env.AGENT_MODEL !== "demo" && Boolean(process.env.RUNWARE_API_KEY?.trim());
const model = useRunware ? new RunwareModel() : new DemoModel();

function json(response: import("node:http").ServerResponse, status: number, body: unknown): void {
  response.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
  });
  response.end(JSON.stringify(body));
}

async function body(request: import("node:http").IncomingMessage): Promise<Record<string, unknown>> {
  let raw = "";
  for await (const chunk of request) {
    raw += String(chunk);
    if (raw.length > 50_000) throw new Error("Request body is too large.");
  }
  return (raw ? JSON.parse(raw) : {}) as Record<string, unknown>;
}

const server = createServer(async (request, response) => {
  try {
    if (request.method === "OPTIONS") {
      response.writeHead(204, {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
      });
      response.end();
      return;
    }

    if (request.method === "GET" && request.url === "/health") {
      json(response, 200, { status: "ok", service: "agent-harness", mode: useRunware ? "runware" : "demo" });
      return;
    }

    if (request.method === "GET" && request.url === "/") {
      json(response, 200, {
        service: "Agent Harness Learning Lab",
        status: "online",
        mode: useRunware ? "runware" : "demo",
        endpoints: ["GET /health", "POST /run", "POST /multi"],
      });
      return;
    }

    if (request.method === "GET" && request.url === "/run") {
      json(response, 200, {
        endpoint: "/run",
        method: "POST",
        body: { input: "calculate 7 * 8" },
        example: "curl -X POST https://harness.vdcomputers.in/run -H 'Content-Type: application/json' -d '{\"input\":\"calculate 7 * 8\"}'",
      });
      return;
    }

    if (request.method === "GET" && request.url === "/multi") {
      json(response, 200, {
        endpoint: "/multi",
        method: "POST",
        body: { task: "Explain a safe deployment workflow" },
      });
      return;
    }

    if (request.method === "POST" && request.url === "/run") {
      const input = String((await body(request)).input ?? "").trim();
      if (!input) return json(response, 400, { error: "input is required" });
      const run = await new OneAgentHarness(model, tools).run(input);
      json(response, 200, { answer: run.answer, steps: run.steps, trace: run.trace });
      return;
    }

    if (request.method === "POST" && request.url === "/multi") {
      const task = String((await body(request)).task ?? "").trim();
      if (!task) return json(response, 400, { error: "task is required" });
      const run = await new MultiAgentHarness(model).run(task);
      json(response, 200, run);
      return;
    }

    json(response, 404, { error: "not found" });
  } catch (error) {
    json(response, 500, { error: error instanceof Error ? error.message : "internal error" });
  }
});

server.listen(port, "0.0.0.0", () => {
  console.log(`Agent harness API listening on port ${port} (${useRunware ? "runware" : "demo"} mode)`);
});
