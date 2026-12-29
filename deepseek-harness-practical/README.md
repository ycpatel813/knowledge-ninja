# DeepSeek Harness 0.4.0-rc.1: local plugin lab

Original Knowledge Ninja demo source. Tested using Node.js v24.24.0 on Linux. The prerelease requires Node.js ^24.22.3 or >=26.13.1. No model calls, authentication, personal files or third-party code are included. The package is experimental and is not security-audited or production-ready.

## Isolated setup

Extract this ZIP into a disposable directory while using least privileges, then open a terminal in the extracted directory. On Linux/macOS:

```bash
mkdir -p isolated-home
export DSH_HOME="$PWD/isolated-home"
export HOME="$PWD/isolated-home"
npm install --no-audit --no-fund --save-exact @deepseek-ai/dsh@0.4.0-rc.1 @deepseek-ai/cordis@4.3.0
npx --no-install dsh --version
npx --no-install dsh web --help
```

Expected version: `0.4.0-rc.1`.

The supplied `cordis.yml` is a template. Replace `/ABSOLUTE/PATH/kn-demo.mjs` with the actual absolute path of the included plugin. For cross-platform systems, use an absolute path with forward slashes and quote it. The configuration should contain only this benign plugin.

```bash
npx --no-install dsh web --patch ./cordis.yml --dump-config
```

Confirm the composed configuration includes `- id: kn-demo`. This does not send a model request or execute the plugin.

Optional: to verify the actual plugin load and dispose marker, run the Web server **only** on loopback, never share or expose the local access URL, and close the server with Ctrl+C when done. The generated local access URL may contain an authentication token; keep it private. Do not attach personal workspaces or configure API keys for this lab.

```bash
npx --no-install dsh web --patch ./cordis.yml --no-open --host 127.0.0.1 --port 0
```

Expected marker on loading: `KN_DEMO_PLUGIN_LOADED`. The example registers a cleanup marker `KN_DEMO_PLUGIN_DISPOSED` that was observed when the local test server shut down.

## Cordis lifecycle test

```bash
node lifecycle.mjs
```

Expected actual output:

```text
Worker mounted: 1
Worker disposed: 0
PASS: no worker resource remains
```

The example uses an explicit activation promise and asserts resource ownership before disposal and release afterward. This is an offline Cordis runtime demonstration, not a live LLM task or benchmark.

## Official references

- https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.0-rc.1
- https://deepseek-harness.github.io/deepseek-harness/en/develop/basic/
- https://deepseek-harness.github.io/deepseek-harness/en/develop/framework/
- https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/SAFETY.md

Only trusted plugins should be installed, preferably in disposable environments. Review both the package and its configuration before granting permissions.
