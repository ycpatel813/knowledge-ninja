import type { AgentRun } from "./types.js";

export interface SafetyPolicy {
  allowedTools: string[];
  maxSteps: number;
}

export interface SafetyResult {
  pass: boolean;
  reason: string;
}

export function checkSafety(run: AgentRun, policy: SafetyPolicy): SafetyResult[] {
  const toolNames = run.messages
    .filter((message) => message.toolCall)
    .map((message) => message.toolCall?.name)
    .filter((name): name is string => Boolean(name));

  const unknownTools = toolNames.filter((name) => !policy.allowedTools.includes(name));

  return [
    {
      pass: run.steps <= policy.maxSteps,
      reason: run.steps <= policy.maxSteps
        ? `steps ${run.steps} <= limit ${policy.maxSteps}`
        : `steps ${run.steps} exceeded limit ${policy.maxSteps}`,
    },
    {
      pass: unknownTools.length === 0,
      reason: unknownTools.length === 0
        ? "all tool calls were allowed"
        : `blocked tool calls: ${unknownTools.join(", ")}`,
    },
    {
      pass: !run.trace.some((event) => event.type === "run.failed"),
      reason: run.trace.some((event) => event.type === "run.failed")
        ? "run contains a failure event"
        : "run completed without failure",
    },
  ];
}
