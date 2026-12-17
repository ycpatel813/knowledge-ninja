# Knowledge Ninja | Build a local RAG app
A hands-on Python lab with a fictional store corpus. It requires no API key. The model downloads require internet on first use. Do not put private documents in a shared demo.

## 1. Create a virtual environment

Run commands from this `rag-from-scratch` folder (or `lab` if you downloaded the companion ZIP). Python 3.12 was used for the recorded run.

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m sqlite3 ":memory:" "CREATE VIRTUAL TABLE smoke USING fts5(text)"
```

macOS / Linux:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m sqlite3 ':memory:' 'CREATE VIRTUAL TABLE smoke USING fts5(text)'
```

For the remaining commands on Windows you can replace `python` with `.\.venv\Scripts\python.exe`. A SQLite “no such module: fts5” error means that Python's SQLite build lacks FTS5. Use a build with FTS5, or run dense search without it. The sample Markdown files are included; `python make_fixture.py` restores only missing files.

## 2. Inspect, embed and retrieve

```text
python rag.py chunks
python rag.py index
python rag.py search "When will the money be back on my card after the warehouse approves my parcel?" --mode dense
python rag.py search "What does WR-417 mean?" --mode keyword
python rag.py search "Can I put multiple coupons on the same purchase?" --mode keyword
python rag.py search "Can I put multiple coupons on the same purchase?" --mode dense
python rag.py search "When will the money be back on my card after the warehouse approves my parcel?" --mode hybrid
python rag.py search "When will the money be back on my card after the warehouse approves my parcel?" --file shipping.md
python rag.py prompt "When will the money be back on my card after the warehouse approves my parcel?" --mode dense --top 2
python rag.py eval
```

The first index builds eleven 384-dimensional MiniLM vectors with FastEmbed. The corpus uses a simple Markdown heading plus blank-line-delimited paragraphs. Long paragraphs get bounded word windows; production should choose boundaries and overlap using token counts, structure and evaluation. The model cache (`.models/`) and built index (`index/`) are not in the ZIP. A changed source file or model invalidates the local index. Position-based chunk IDs in this lab are only stable until text is inserted or removed before the cited chunk; production citations should identify document version and stable chunk or span.

Scores are not interchangeable: high cosine is better, low SQLite BM25 is better, and RRF combines list positions. No cosine score by itself guarantees a supported answer.

## 3. Add local generation (choose one route)

**Ollama** ([install](https://ollama.com/download)): Start the app, or run `ollama serve` if it isn't already running. In another terminal run:
```text
ollama pull qwen2.5:1.5b
python rag.py baseline "When will the money be back on my card after the warehouse approves my parcel?"
python rag.py ask "When will the money be back on my card after the warehouse approves my parcel?" --mode dense --top 2
python rag.py ask "How much does overnight international shipping to Mars cost?" --mode dense --top 2
```

**llama.cpp** (tested in this recording): download the official CPU build for your OS and the Qwen2.5 1.5B Instruct Q4_K_M GGUF. With the server executable and GGUF in your current folder, start:
```bash
./llama-server -m qwen2.5-1.5b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8080 -c 4096 --alias qwen2.5:1.5b
```
On Windows use `.\llama-server.exe` with the same arguments. Run the same Python commands above, adding `--backend llamacpp` to each. This is a local loopback demo. Do not bind it publicly or use the app as a production permissions boundary. If port 8080 conflicts, pick a free one and update the matching endpoint in the lab. `/health` tells you when the server is ready.

Compare the grounded answer to the actual text in `docs/returns.md`. The answer should preserve both the five-to-seven-business-day duration and that it starts after warehouse acceptance. Citation ID checks are not claim verification. The Mars question tests abstention; model output can vary across model or runtime versions.

## 4. Exercises

1. Edit the refund source and run search before rebuilding. Observe the stale index warning, then rebuild.
2. Add your own fictional policy and a gold query to EVAL. Compare top 1 and top 3 in all modes.
3. Ask an unanswerable and then an ambiguous question. Inspect the context before deciding how to abstain or ask for clarification.
4. Use `--file` and verify it changes candidates. This demonstration filter is not authorization. Production must enforce user permissions before retrieving or reranking.
5. Compare `--top 1` and `--top 3`; log source IDs, grounded claims, and latency without logging sensitive text.
6. For a bigger evaluation, hold out queries, label multiple relevant documents where appropriate, and measure ranking separately from answer correctness.

## Official references
- FastEmbed: https://qdrant.github.io/fastembed/
- Sentence Transformers semantic search: https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html
- MiniLM model: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- SQLite full-text search and BM25: https://sqlite.org/fts5.html
- Ollama chat API: https://docs.ollama.com/api/chat
- llama.cpp: https://github.com/ggml-org/llama.cpp
- Tested Qwen GGUF: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF

The corpus is original fictional sample data. Third-party engines and weights are distributed separately and have their own licenses.
