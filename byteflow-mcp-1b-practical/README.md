# Knowledge Ninja: Byteflow MCP 1B local practical
This tutorial tests DifferentByte's December 2026 specialized English tool calling model, using its Q6_K GGUF weights (851,471,648 bytes). The model card states Apache-2.0; model files are not redistributed here.

Official references:
- https://huggingface.co/nikhildb/byteflow-mcp-1b
- https://github.com/ggml-org/llama.cpp/releases/tag/b13805
- https://modelcontextprotocol.io/docs/develop/build-server

## Reproduce
Install Python 3.12 and the llama.cpp CPU build b13805 for your platform from the official release above. Put the llama-server binary on PATH. Then download the official model:

```bash
curl -L -o model-q6_k.gguf https://huggingface.co/nikhildb/byteflow-mcp-1b/resolve/main/gguf/model-q6_k.gguf
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
llama-server -m model-q6_k.gguf --host 127.0.0.1 --port 8091 --alias byteflow-mcp-1b --jinja --ctx-size 2048 --threads 6 --gpu-layers 0
```

In a second terminal, activate the same Python environment and run:
```bash
python demo.py
```

On Windows, use `.venv\Scripts\Activate.ps1`, `curl.exe` and the matching Windows llama.cpp CPU release.

## How it works
The Python program discovers read-only tools from a real MCP stdio server, sends OpenAI-style JSON tool definitions to a local llama.cpp endpoint, validates the generated name and input, and executes the permitted function through the MCP client. The two tools return numbers for fictional products. A separate pair of deterministic negative guard tests confirms that unknown tools and unfamiliar SKUs are rejected before execution.

The model is specialized for English tool calling. Three success cases on a small synthetic fixture do not establish general model accuracy. Timing depends on the CPU, runtime and input; GGUF file size does not include working memory. Keep the service on loopback; do not put an unauthenticated inference endpoint on a network. No personal records, credentials or API keys are used. For production, add access control, sandboxing, timeouts, retries, audit logging, and model quality evaluations.
