import type { Tool, ToolResult } from "./types.js";

const result = (name: string, output: string, ok = true): ToolResult => ({ name, output, ok });

export const tools: Tool[] = [
  {
    name: "calculator",
    description: "Evaluate basic arithmetic. Input: { expression: string }.",
    async run(input) {
      const expression = String(input.expression ?? "");

      if (!/^[0-9+*/().%\s-]+$/.test(expression)) {
        return result("calculator", "Rejected unsafe expression.", false);
      }

      try {
        const value = Function(`"use strict"; return (${expression})`)();
        return result("calculator", String(value));
      } catch {
        return result("calculator", "Could not evaluate expression.", false);
      }
    },
  },
  {
    name: "remember",
    description: "Store a learning note for this run. Input: { note: string }.",
    async run(input) {
      const note = String(input.note ?? "").trim();
      return note
        ? result("remember", `Remembered: ${note}`)
        : result("remember", "A note is required.", false);
    },
  },
];
