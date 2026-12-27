# Two practical Knowledge Ninja Shorts — 27 December 2026

## Vercel vgpu: test rendered pixels

Prerequisites: Node.js 24, npm (or pnpm), and a WebGPU adapter. On compatible GPU-less Linux, use the official portable CPU renderer. Tested on vgpu 0.7.1, Node.js 24.24.0, and a CPU llvmpipe adapter.

```bash
npm ci
npx vgpu doctor
# If needed on supported GPU-less Linux:
npx vgpu install-software-renderer
npx vgpu doctor
node pixel-test.mjs
node pixel-test.mjs --wrong
```

Verified results:
- Correct shader: RGBA [0,255,0,255], successful exit.
- Intentional color bug: RGBA [0,0,255,255], assertion fails (expected nonzero exit).

[Official article](https://vercel.com/blog/building-vgpu-a-webgpu-library-designed-by-and-for-agents) · [Source](https://github.com/vercel-labs/vgpu)

## Cloudflare Durable Objects SQLite export

The example uses a fictional Worker, not a live account. Requires supported global SQLite-backed Durable Objects, cf CLI 1.0+ and at least Editor permissions. Replace the fictional names with your authorized test Worker, class and object.

```bash
cf durable-objects export --worker helpdesk-demo --class Room --name support
sqlite3 -readonly support.sqlite "PRAGMA table_info(messages);"
```

Try the locally tested synthetic fixture without a Cloudflare account:
```bash
python local-schema.py
```

Verified: columns id, body; priority is absent; querying it fails, and an attempted mutation fails in read-only mode. The companion fixture uses a temporary directory to avoid overwriting any exported database. No real Cloudflare export was performed. Cold storage may lag recent writes; verify export completeness and freshness. Local file edits never alter production.

[Cloudflare docs](https://developers.cloudflare.com/durable-objects/observability/export-database/) · [Official announcement](https://developers.cloudflare.com/changelog/post/2026-12-22-durable-objects-export/)

Original educational demos; no third-party footage, production data, or credentials.
