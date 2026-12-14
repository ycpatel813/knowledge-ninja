import { readdir, readFile, writeFile } from "node:fs/promises";
import { resolve, relative, sep } from "node:path";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import type { Tool } from "./types.js";

const execFileAsync = promisify(execFile);
function getWorkspace(): string {
  return resolve(process.env.HARNESS_WORKSPACE ?? process.cwd());
}

function safePath(input: unknown): string {
  const workspace = getWorkspace();
  const requested = String(input ?? ".");
  const target = resolve(workspace, requested);
  const isInside = target === workspace || target.startsWith(`${workspace}${sep}`);
  if (!isInside) throw new Error("Path must stay inside HARNESS_WORKSPACE.");
  return target;
}

export const codingTools: Tool[] = [
  {
    name: "list_files",
    description: "List files in the workspace. Input: { path?: string }.",
    parameters: {
      type: "object",
      properties: { path: { type: "string", description: "Relative directory path" } },
    },
    async run(input) {
      const entries = await readdir(safePath(input.path), { withFileTypes: true });
      return { name: "list_files", ok: true, output: entries.map((entry) => `${entry.isDirectory() ? "dir " : "file"} ${entry.name}`).join("\n") };
    },
  },
  {
    name: "read_file",
    description: "Read a UTF-8 text file. Input: { path: string }.",
    parameters: { type: "object", required: ["path"], properties: { path: { type: "string" } } },
    async run(input) {
      return { name: "read_file", ok: true, output: await readFile(safePath(input.path), "utf8") };
    },
  },
  {
    name: "search_text",
    description: "Search text in files using ripgrep. Input: { query: string, path?: string }.",
    parameters: {
      type: "object",
      required: ["query"],
      properties: { query: { type: "string" }, path: { type: "string" } },
    },
    async run(input) {
      try {
        const result = await execFileAsync("rg", ["-n", String(input.query), String(input.path ?? ".")], { cwd: getWorkspace() });
        return { name: "search_text", ok: true, output: result.stdout || "No matches." };
      } catch (error) {
        const output = error && typeof error === "object" && "stdout" in error ? String(error.stdout) : "No matches.";
        return { name: "search_text", ok: true, output: output || "No matches." };
      }
    },
  },
  {
    name: "write_file",
    description: "Write a UTF-8 file inside the workspace. Input: { path: string, content: string }.",
    parameters: {
      type: "object",
      required: ["path", "content"],
      properties: { path: { type: "string" }, content: { type: "string" } },
    },
    async run(input) {
      const path = safePath(input.path);
      await writeFile(path, String(input.content ?? ""), "utf8");
      return { name: "write_file", ok: true, output: `Wrote ${relative(getWorkspace(), path)}` };
    },
  },
  {
    name: "run_tests",
    description: "Run the project's npm test script. Input: {}.",
    parameters: { type: "object", properties: {} },
    async run() {
      try {
        const result = await execFileAsync("npm", ["test", "--", "--runInBand"], { cwd: getWorkspace(), timeout: 120_000 });
        return { name: "run_tests", ok: true, output: `${result.stdout}\n${result.stderr}`.trim() };
      } catch (error) {
        return { name: "run_tests", ok: false, output: String(error) };
      }
    },
  },
];
