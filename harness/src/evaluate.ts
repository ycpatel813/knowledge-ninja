import type { AgentRun } from "./types.js";

export interface EvalCase {
  input: string;
  mustContain: string;
}

export function evaluate(run: AgentRun, test: EvalCase): { pass: boolean; reason: string } {
  const pass = run.answer.toLowerCase().includes(test.mustContain.toLowerCase());
  return {
    pass,
    reason: pass ? "answer matched expected signal" : `answer did not contain ${JSON.stringify(test.mustContain)}`,
  };
}
