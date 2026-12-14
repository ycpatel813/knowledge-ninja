import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import type { Message, Model, Tool } from "./types.js";

interface RunwareResponse {
  choices?: Array<{
    message?: {
      role?: "assistant";
      content?: string | null;
      tool_calls?: Array<{
        id?: string;
        function?: { name?: string; arguments?: string };
      }>;
    };
  }>;
}

interface CacheEntry {
  createdAt: number;
  response: Message;
}

type ResponseCache = Record<string, CacheEntry>;

/** OpenAI-compatible Runware adapter with a local response cache. */
export class RunwareModel implements Model {
  private readonly apiKey = process.env.RUNWARE_API_KEY;
  private readonly model = process.env.RUNWARE_MODEL ?? "minimax:m3@0";
  private readonly cacheEnabled = process.env.RUNWARE_CACHE !== "false";
  private readonly cacheFile = resolve(process.env.RUNWARE_CACHE_FILE ?? ".cache/runware-responses.json");
  private readonly cacheTtlMs = Number(process.env.RUNWARE_CACHE_TTL_MS ?? 604_800_000);
  private readonly timeoutMs = Number(process.env.RUNWARE_TIMEOUT_MS ?? 45_000);
  private readonly maxRetries = Number(process.env.RUNWARE_MAX_RETRIES ?? 2);

  async complete(messages: Message[], tools: Tool[]): Promise<Message> {
    console.log("RunwareModel.complete called with messages:", messages, "and tools:", tools);

    if (!this.apiKey?.trim()) {
      return {
        role: "assistant",
        content: "Runware is not configured, so I cannot call the coding model yet. Running in demo mode is safe; set RUNWARE_API_KEY to enable coding tools.",
      };
    }

    const cacheKey = this.getCacheKey(messages, tools);
    if (this.cacheEnabled) {
      const cached = await this.readCache(cacheKey);
      if (cached) {
        console.log(`[cache] Runware hit (${this.model})`);
        return cached;
      }
      console.log(`[cache] Runware miss (${this.model})`);
    }

    const response = await this.fetchWithRetry("https://api.runware.ai/v1/chat/completions", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${this.apiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model: this.model,
        messages: messages.map((message) => ({
          role: message.role,
          content: message.content,
          ...(message.role === "tool" && message.toolCallId
            ? { tool_call_id: message.toolCallId }
            : {}),
          ...(message.toolCall
            ? {
                tool_calls: [{
                  id: message.toolCall.id ?? "call_harness",
                  type: "function",
                  function: {
                    name: message.toolCall.name,
                    arguments: JSON.stringify(message.toolCall.input),
                  },
                }],
              }
            : {}),
        })),
        tools: tools.map((tool) => ({
          type: "function",
          function: {
            name: tool.name,
            description: tool.description,
            parameters: tool.parameters ?? { type: "object", additionalProperties: true },
          },
        })),
        temperature: 0.1,
      }),
    });

    if (!response.ok) {
      throw new Error(`Runware request failed (${response.status}): ${await response.text()}`);
    }

    const payload = (await response.json()) as RunwareResponse;
    const assistant = payload.choices?.[0]?.message;
    const call = assistant?.tool_calls?.[0];

    if (call?.function?.name) {
      let input: Record<string, unknown>;
      try {
        input = JSON.parse(call.function.arguments ?? "{}") as Record<string, unknown>;
      } catch {
        input = {};
      }

      const result = {
        role: "assistant" as const,
        content: assistant?.content ?? `Calling ${call.function.name}`,
        toolCall: { id: call.id, name: call.function.name, input },
      };
      if (this.cacheEnabled) await this.writeCache(cacheKey, result);
      return result;
    }

    const result = {
      role: "assistant" as const,
      content: assistant?.content ?? "The model returned no content.",
    };
    if (this.cacheEnabled) await this.writeCache(cacheKey, result);
    return result;
  }

  private async fetchWithRetry(url: string, init: RequestInit): Promise<Response> {
    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      try {
        const response = await fetch(url, { ...init, signal: AbortSignal.timeout(this.timeoutMs) });
        if (response.ok || response.status < 500 || attempt === this.maxRetries) return response;
      } catch (error) {
        if (attempt === this.maxRetries) throw error;
      }
      const delayMs = 250 * 2 ** attempt;
      console.warn(`[runware] retry ${attempt + 1}/${this.maxRetries} after ${delayMs}ms`);
      await new Promise((resolveDelay) => setTimeout(resolveDelay, delayMs));
    }
    throw new Error("Runware request did not return a response.");
  }

  private getCacheKey(messages: Message[], tools: Tool[]): string {
    return createHash("sha256")
      .update(JSON.stringify({ model: this.model, messages, tools }))
      .digest("hex");
  }

  private async readCache(key: string): Promise<Message | undefined> {
    try {
      const cache = JSON.parse(await readFile(this.cacheFile, "utf8")) as ResponseCache;
      const entry = cache[key];
      if (!entry) return undefined;
      if (Date.now() - entry.createdAt > this.cacheTtlMs) {
        delete cache[key];
        await writeFile(this.cacheFile, JSON.stringify(cache, null, 2), "utf8");
        return undefined;
      }
      return entry.response;
    } catch {
      return undefined;
    }
  }

  private async writeCache(key: string, response: Message): Promise<void> {
    try {
      await mkdir(dirname(this.cacheFile), { recursive: true });
      let cache: ResponseCache = {};
      try {
        cache = JSON.parse(await readFile(this.cacheFile, "utf8")) as ResponseCache;
      } catch {
        // Start with an empty cache when the file does not exist yet.
      }
      cache[key] = { createdAt: Date.now(), response };
      await writeFile(this.cacheFile, JSON.stringify(cache, null, 2), "utf8");
    } catch {
      // Cache failures must never break an agent run.
    }
  }
}
