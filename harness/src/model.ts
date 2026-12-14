import type { Message, Model, Tool } from "./types.js";

export class DemoModel implements Model {
  async complete(messages: Message[], _tools: Tool[]): Promise<Message> {
    const latest = messages.at(-1)?.content ?? "";
    const previousTool = messages.at(-1)?.toolResult;

    if (previousTool) {
      return { role: "assistant", content: `The tool reported: ${previousTool.output}` };
    }

    if (latest.startsWith("[planner]")) {
      return {
        role: "assistant",
        content: "Plan: clarify the goal, split it into small tasks, identify risks, then define a success check.",
      };
    }

    if (latest.startsWith("[researcher]")) {
      return {
        role: "assistant",
        content: "Research: inspect the available context, collect relevant evidence, and report assumptions separately from facts.",
      };
    }

    if (latest.startsWith("[reviewer]")) {
      return {
        role: "assistant",
        content: "Review: verify that the plan addresses the goal, flag unsupported claims, and recommend the safest next step.",
      };
    }

    const arithmetic = latest.match(/(?:calculate|what is)\s+([0-9+*/().%\s-]+)/i);
    if (arithmetic) {
      return {
        role: "assistant",
        content: "I will calculate that.",
        toolCall: { name: "calculator", input: { expression: arithmetic[1].trim() } },
      };
    }

    if (/remember/i.test(latest)) {
      return {
        role: "assistant",
        content: "I will save that note.",
        toolCall: { name: "remember", input: { note: latest.replace(/.*remember/i, "").trim() } },
      };
    }

    return { role: "assistant", content: `I am the demo agent. You asked: ${latest}` };
  }
}
