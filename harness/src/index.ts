import { OneAgentHarness } from "./agent.js";
import { loadEnv } from "./config.js";
import { evaluate } from "./evaluate.js";
import { DemoModel } from "./model.js";
import { RunwareModel } from "./runware-model.js";
import { codingTools } from "./coding-tools.js";
import { browserTools } from "./browser-tools.js";
import { tools } from "./tools.js";

loadEnv();

const input = process.argv.slice(2).join(" ") || "What is 12 * (3 + 2)?";
const useRunware = process.env.AGENT_MODEL !== "demo" && Boolean(process.env.RUNWARE_API_KEY?.trim());
const model = useRunware ? new RunwareModel() : new DemoModel();
const browserEnabled = process.env.BROWSER_HARNESS === "true";
const availableTools = useRunware
  ? [...tools, ...codingTools, ...(browserEnabled ? browserTools : [])]
  : tools;
const run = await new OneAgentHarness(model, availableTools).run(input);

console.log(`\nAgent: ${run.answer}`);
console.log(`Steps: ${run.steps}`);
const expectedSignal = /calculate|what is|remember/i.test(input) ? "tool reported" : "asked";
console.log(`Eval: ${evaluate(run, { input, mustContain: expectedSignal }).pass ? "PASS" : "REVIEW"}`);

console.log("\nTrace:");
for (const event of run.trace) {
  console.log(`${event.type.padEnd(16)} ${JSON.stringify(event.data)}`);
}
