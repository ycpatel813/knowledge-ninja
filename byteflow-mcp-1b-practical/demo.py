import asyncio
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BASE = "http://127.0.0.1:8091/v1/chat/completions"
CASES = [
    ("Check available stock for SKU KB-101.", "get_stock", "KB-101", 7),
    ("What is the price of SKU MS-202 in rupees?", "get_price", "MS-202", 599),
    ("Check available stock for SKU MS-202.", "get_stock", "MS-202", 12),
]
ALLOW = {"get_stock", "get_price"}

def validate_call(name, args):
    if name not in ALLOW:
        raise ValueError("Tool not allowed")
    if not isinstance(args, dict) or set(args) != {"sku"}:
        raise ValueError("Invalid argument shape")
    if args["sku"] not in {"KB-101", "MS-202"}:
        raise ValueError("Unknown SKU")

def ask(prompt, tools):
    payload = {
        "model": "byteflow-mcp-1b",
        "messages": [{"role": "user", "content": prompt}],
        "tools": tools, "tool_choice": "auto", "temperature": 0,
        "max_tokens": 128, "stream": False,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(BASE, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=90) as response:
        data = json.load(response)
    elapsed = time.perf_counter() - start
    return data["choices"][0]["message"], round(elapsed, 2)

async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("tools_server.py"))],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            catalog = (await session.list_tools()).tools
            tools = [{"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": t.inputSchema}} for t in catalog]
            print("MCP discovery:", ", ".join(t.name for t in catalog), flush=True)
            passed = 0
            for prompt, expected_name, expected_sku, expected_val in CASES:
                print("REQUEST:", prompt, flush=True)
                message, seconds = await asyncio.to_thread(ask, prompt, tools)
                calls = message.get("tool_calls") or []
                if len(calls) != 1:
                    print("FAIL: expected one tool call;", json.dumps(message, ensure_ascii=False), flush=True)
                    continue
                func = calls[0]["function"]
                name, args = func["name"], json.loads(func["arguments"])
                print("MODEL:", json.dumps({"name": name, "arguments": args}), flush=True)
                try:
                    validate_call(name, args)
                    result = await session.call_tool(name, args)
                    value = result.content[0].text
                    okay = not result.isError and name == expected_name and args["sku"] == expected_sku and int(value) == expected_val
                    print("MCP RESULT:", value, "|", "PASS" if okay else "FAIL", "|", seconds, "sec", flush=True)
                    passed += int(okay)
                except (ValueError, TypeError, IndexError) as ex:
                    print("DENIED:", str(ex), flush=True)
            for name, args in [("delete_stock", {"sku": "KB-101"}), ("get_stock", {"sku": "PRIVATE"})]:
                try:
                    validate_call(name, args)
                except ValueError as ex:
                    print("HOST GUARD:", name, "|", str(ex), "| PASS", flush=True)
                else:
                    raise AssertionError("Guard failed")
            print(f"TOOL SELECTION: {passed}/{len(CASES)} passed", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
