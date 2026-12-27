# Knowledge Ninja — OpenUI generative support dashboard (local lab)

An original demonstration of OpenUI Lang and the actual React renderer with a fictional ticket queue. This intentionally uses a hand-authored response fixture, not a live model call; the replay simulates streaming line by line. No keys, secrets or personal data are necessary.

## Reproduce
Requires Node.js 24 (tested v24.24.0), npm, and a current browser.

```sh
npm ci --ignore-scripts
npm run build
npm test
```

Open index.html locally in Chrome/Edge. Compare Plain text and OpenUI render, select High under Priority (2 rows), replay the stream, then test an unknown component (diagnostic: unknown-component). Restore the OpenUI render.

For Linux only, optional real headless Chromium test:
```sh
npm run test:browser
```
This script uses packaged Chromium and produces screenshots locally. It is optional on Windows; manually open index.html to test the UI. The regular DOM test is platform-independent.

Actual tests passed: OpenUI 1.4.2 displayed 3 metric cards and 5 ticket rows. High priority filter reduced the count to 2. UnknownWidget was not rendered and the unknown-component diagnostic appeared. Replay restored the complete response. Both DOM and real Chromium checks passed; no page errors.

## Architecture
- library.jsx defines four allowlisted React components with Zod schemas, a generated library prompt, original synthetic tickets and a structured response fixture.
- main.jsx uses the actual @openuidev/react-lang Renderer and local interaction/state.
- style.css defines original presentation.
- test.mjs verifies DOM rendering and interactions.
- browser-test.mjs verifies the same behavior in Linux headless Chromium, including actual screenshots.

For live integration, use a model provider on your backend, pass the generated library prompt, stream validated OpenUI Lang to the Renderer. Keep credentials server-side, validate and authorize tools/actions; UI restrictions are not a complete security boundary.

Official sources: https://github.com/thesysdev/openui and https://www.openui.com/docs/openui-lang/renderer ; component definition: https://www.openui.com/docs/openui-lang/defining-components.
