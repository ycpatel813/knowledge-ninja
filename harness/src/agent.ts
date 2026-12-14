import type { AgentRun, Message, Model, Tool } from "./types.js";
import { Tracer } from "./trace.js";

export class OneAgentHarness {
  constructor(
    private readonly model: Model,
    private readonly tools: Tool[],
    private readonly maxSteps = 8,
  ) {}

  async run(userInput: string): Promise<AgentRun> {
    const tracer = new Tracer();
    const messages: Message[] = [
      { role: "system", content: "You are a helpful learning agent. Use tools when useful." },
      { role: "user", content: userInput },
    ];

    tracer.add("run.started", { input: userInput });

    try {
      for (let step = 1; step <= this.maxSteps; step++) {
        tracer.add("model.called", { step, messageCount: messages.length });
        const response = await this.model.complete(messages, this.tools);
        messages.push(response);

        if (!response.toolCall) {
          tracer.add("run.finished", { steps: step });
          return { answer: response.content, messages, trace: tracer.events, steps: step };
        }

        const tool = this.tools.find((candidate) => candidate.name === response.toolCall?.name);
        tracer.add("tool.called", { step, name: response.toolCall.name, input: response.toolCall.input });
        const toolResult = tool
          ? await tool.run(response.toolCall.input)
          : { name: response.toolCall.name, output: "Unknown tool.", ok: false };

        const maxOutput = Number(process.env.HARNESS_MAX_TOOL_OUTPUT_CHARS ?? 12_000);
        if (toolResult.output.length > maxOutput) {
          const removed = toolResult.output.length - maxOutput;
          toolResult.output = `${toolResult.output.slice(0, maxOutput)}\n[output truncated; ${removed} characters omitted]`;
          tracer.add("tool.output_truncated", { step, name: toolResult.name, removed });
        }

        tracer.add("tool.finished", { step, name: toolResult.name, ok: toolResult.ok });
        messages.push({
          role: "tool",
          content: toolResult.output,
          toolResult,
          toolCallId: response.toolCall.id,
        });
      }

      throw new Error(`Agent exceeded the ${this.maxSteps}-step limit.`);
    } catch (error) {
      tracer.add("run.failed", { error: error instanceof Error ? error.message : String(error) });
      throw Object.assign(error instanceof Error ? error : new Error(String(error)), { trace: tracer.events });
    }
  }
}
