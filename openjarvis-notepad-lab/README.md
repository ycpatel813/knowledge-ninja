# Knowledge Ninja - OpenJarvis custom Notepad practical

A local personal assistant saves, reads and searches synthetic notes with a custom OpenJarvis BaseTool backed by SQLite. The model chooses actual OpenAI-compatible tool calls; this is not a scripted model response. Nothing here connects to a personal account or uses paid inference.

## Tested
- OpenJarvis commit `33c611d1d4e485971874b479db23ac6ad3ff8d29`, 63 locked core dependencies, Python 3.12.16.
- llama.cpp b6000, Qwen2.5-0.5B-Instruct GGUF Q4_K_M, on CPU, loopback only.
- Actual query results and test output: `live-save.log`, `live-read.log`, `live-search.log`, `tests.log`.
- Save, read in fresh process, search in another process: 3 successful model-selected tool calls. Persisted SQLite row: release | Deploy Friday at 4 PM. (The model omitted the punctuation from the saved body.)
- Five separate deterministic tool tests passed, including path and invalid operation rejection, duplicate protection and parameterized SQL.

## Reproduce on Linux / WSL2
Install Python 3.12 and uv. Clone the pinned OpenJarvis release and install the core environment:

```bash
git clone https://github.com/open-jarvis/OpenJarvis.git upstream
git -C upstream checkout 33c611d1d4e485971874b479db23ac6ad3ff8d29
(cd upstream && uv sync --locked --no-dev)
```

Obtain the official llama.cpp b6000 runtime and Qwen2.5 0.5B GGUF model:
- https://github.com/ggml-org/llama.cpp/releases/tag/b6000
- https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF

Run the original lab with those absolute paths (weights and runtime are not redistributed):

```bash
bash run_demo.sh /path/to/llama-server /path/to/qwen2.5-0.5b-instruct-q4_k_m.gguf
```

Or run the five standalone tests:

```bash
OPENJARVIS_HOME="$PWD/state" upstream/.venv/bin/python -m unittest -v test_notepad.py
```

The host chooses the database filename, not the model. The notepad tool permits save, read and search only; it won't overwrite an existing title or accept arbitrary paths. It uses parameterized SQL and size limits. Repeated runs use fresh test databases. The model may still make incorrect arguments or answers; check tool results and database state. This is a custom SQLite store, not OpenJarvis's built-in memory backend. Production notes need access control, encryption, backup and policy beyond this demonstration.

## Official documentation
- https://github.com/open-jarvis/OpenJarvis
- https://open-jarvis.github.io/OpenJarvis/user-guide/tools/
- https://open-jarvis.github.io/OpenJarvis/architecture/engine/
