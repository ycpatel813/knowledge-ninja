import type { TraceEvent } from "./types.js";

export class Tracer {
  readonly events: TraceEvent[] = [];

  add(type: TraceEvent["type"], data: Record<string, unknown> = {}): void {
    this.events.push({ at: new Date().toISOString(), type, data });
  }
}
