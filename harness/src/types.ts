export type Role = "system" | "user" | "assistant" | "tool";

export interface Message {
  role: Role;
  content: string;
  toolCall?: ToolCall;
  toolResult?: ToolResult;
  toolCallId?: string;
}

export interface ToolCall {
  name: string;
  input: Record<string, unknown>;
  id?: string;
}

export interface ToolResult {
  name: string;
  output: string;
  ok: boolean;
}

export interface Tool {
  name: string;
  description: string;
  parameters?: Record<string, unknown>;
  run(input: Record<string, unknown>): Promise<ToolResult>;
}

export interface Model {
  complete(messages: Message[], tools: Tool[]): Promise<Message>;
}

export interface TraceEvent {
  at: string;
  type: "run.started" | "model.called" | "tool.called" | "tool.output_truncated" | "tool.finished" | "run.finished" | "run.failed";
  data: Record<string, unknown>;
}

export interface AgentRun {
  answer: string;
  messages: Message[];
  trace: TraceEvent[];
  steps: number;
}
