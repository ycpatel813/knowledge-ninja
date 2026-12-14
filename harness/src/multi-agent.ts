import type { Message, Model } from "./types.js";

export type AgentRole = "planner" | "researcher" | "reviewer";

export interface AgentResult {
  role: AgentRole;
  answer: string;
}

export interface MultiAgentRun {
  task: string;
  agents: AgentResult[];
  finalAnswer: string;
}

/** Coordinates specialists without giving every agent every responsibility. */
export class MultiAgentHarness {
  constructor(private readonly model: Model) {}

  async run(task: string): Promise<MultiAgentRun> {
    const planner = await this.call("planner", task);
    const researcher = await this.call(
      "researcher",
      `${task}\n\nPlanner output:\n${planner.answer}`,
    );
    const reviewer = await this.call(
      "reviewer",
      `${task}\n\nPlanner output:\n${planner.answer}\n\nResearch output:\n${researcher.answer}`,
    );

    const agents = [planner, researcher, reviewer];
    return {
      task,
      agents,
      finalAnswer: [
        "Multi-agent result",
        `Plan: ${planner.answer}`,
        `Research: ${researcher.answer}`,
        `Review: ${reviewer.answer}`,
      ].join("\n\n"),
    };
  }

  private async call(role: AgentRole, input: string): Promise<AgentResult> {
    const messages: Message[] = [
      {
        role: "system",
        content: `You are the ${role} specialist. Return concise, evidence-aware work for the coordinator.`,
      },
      { role: "user", content: `[${role}] ${input}` },
    ];
    const response = await this.model.complete(messages, []);
    return { role, answer: response.content };
  }
}
