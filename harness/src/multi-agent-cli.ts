import { loadEnv } from "./config.js";
import { DemoModel } from "./model.js";
import { MultiAgentHarness } from "./multi-agent.js";
import { RunwareModel } from "./runware-model.js";

loadEnv();

const task = process.argv.slice(2).join(" ") || "Explain how an agent harness should handle a risky file change.";
const useRunware = process.env.AGENT_MODEL !== "demo" && Boolean(process.env.RUNWARE_API_KEY?.trim());
const model = useRunware ? new RunwareModel() : new DemoModel();
const run = await new MultiAgentHarness(model).run(task);

console.log(`\nTask: ${run.task}`);
for (const agent of run.agents) {
  console.log(`\n[${agent.role}]\n${agent.answer}`);
}
console.log(`\n[coordinator]\n${run.finalAnswer}`);
