# Recursive agent harness: ephemeral worker lifecycle

A small local demonstration of a central supervisor and on-demand specialist
workers. A local Qwen 2.5 0.5B Instruct model optionally selects the requested deliverable; Python validates that proposal into an allowlisted workflow and routes capabilities deterministically. Specialist workers are coded tools, not separate LLMs; research is a local source fixture, not live web research. The research notes are an original
curated local fixture with references. The image and MP4 are genuinely rendered,
and the independent QC process probes and decodes the output.

## Requirements
Python 3.10+; Pillow 10.1+; FFmpeg and ffprobe on PATH. Runs offline after setup.
`python -m pip install -r requirements.txt`

## LLM planner (tested on Linux)
Download the official CPU build of [llama.cpp b6000](https://github.com/ggml-org/llama.cpp/releases/tag/b6000)
and [Qwen2.5-0.5B-Instruct-GGUF Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF).
Use the release archive for your OS / CPU; Windows has llama-server.exe.
Model file is 491,400,032 bytes. Verified SHA-256:
`74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`.
Linux CPU b6000 archive SHA-256 from the release API:
`66244356dd242ae3a2510929ec4a840db65a3f9e7ad712918dbf02a266badfa5`.
Compare locally with `sha256sum` or PowerShell `Get-FileHash -Algorithm SHA256`.
On Linux extract the archive and run from its bin directory, using the actual model path:
```bash
./llama-server -m /path/to/qwen2.5-0.5b-instruct-q4_k_m.gguf --alias qwen2.5-0.5b-instruct --host 127.0.0.1 --port 8080 -t 4 -c 2048
```
In another terminal, from this repository's demo directory:
```bash
curl http://127.0.0.1:8080/health
python harness.py --request "Create a five second MP4 explainer video about ephemeral agent harnesses." --dir llm-video --fail-first
python harness.py --request "Create only a poster image about ephemeral agent harnesses, no video." --dir llm-image
python harness.py --request "Give me research notes only about ephemeral agent harnesses." --dir llm-research
```
Each uses actual local inference. The input intent chooses a supported deliverable,
then the supervisor selects registered capabilities. Expect 7, 4, and 3 created
workers, respectively, with zero tracked workers after cleanup. The failure
switch deliberately injects one error. Results are not a benchmark and model
behavior can vary. If the response is invalid, the application rejects it.
The model server is separate; stop it with Ctrl+C when finished.
The three workers in the research chain use a curated fixture, not web access.

## Try it without a model
```sh
python harness.py --output video
python harness.py --output video --dir retry-demo --fail-first
python harness.py --output image --dir image-only
python -m unittest -v
```
Use distinct output directories to avoid stale artifacts. The retry switch
intentionally injects one failure. `--max-depth 2` blocks deeper delegation and
cleans up the workers. `--output research` skips media generation.

Inspect `output/trace.json` for actual process IDs, parent IDs, depth, lifecycle
events and exit status. `output/research.json`, `card.png`, `demo.mp4` and
`quality.json` are retained artifacts; workers exit and are joined/reaped.
No agent is retained in memory after the result. This demo renders a five
second silent title-card video, not a complete spoken tutorial.

## Architecture
Root supervisor -> Research worker -> Source check worker -> Source reader.
After research returns, the supervisor starts Illustration, Video Renderer,
and Quality Checker separately. Each worker requests a registered capability
through a broker. The supervisor owns routing, depth/agent-count/time limits,
bounded retry, and explicit termination of unresponsive Python workers.

For production, expand the narrow LLM planning interface to richer validated action schemas, vetted capability discovery and scoped planning for each subagent; allowlist registries, pass minimal context, validate
artifact paths, track tool permissions and budgets, use unique run IDs and
idempotent writes, and isolate worker processes/containers. Python child
processes are *not* a security sandbox; robust process-tree cancellation
(including FFmpeg grandchildren), resource limits and authorization require a
production supervisor. Do not run arbitrary model-generated shell commands.

## References
- https://openai.github.io/openai-agents-python/multi_agent/
- https://openai.github.io/openai-agents-python/tools/
- https://docs.python.org/3/library/multiprocessing.html
