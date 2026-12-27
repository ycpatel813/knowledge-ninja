# REA shipping calculator lab

A fresh example with a synthetic JavaScript shipping calculator, local static analysis and independent runtime tests. No third-party app or service is involved. Only inspect artifacts you own or are authorized to examine.

## Requirements

Node.js supported by rea-agents 7.2.0: ^22.23.4, ^24.22.1, or >=26.12.1. Tested on Node 24.24.0 (Linux), npm 11.21.3. Run in a clean demo folder.

```sh
npm install --ignore-scripts --save-exact rea-agents@7.2.0
npx --no-install rea --version
npx --no-install rea analyze-javascript-application ./demo-dist --json > evidence.json
node inspect-evidence.cjs
node verify.cjs
```

The CLI result may be a summary with a retained Evidence bundle. This specific small lab produced this shape in our actual run; the helper reads the local path returned by the tool. If a future version changes output shape, consult the official CLI documentation.

Observed from the actual REA run:
- 2 relevant files; 1 parsed JavaScript file; 0 parse failures.
- calculateShipping app.js 1-4
- orderTotal app.js 5-7
- The static graph carries unresolved questions and is not runtime proof.
- All five separate Node assertions passed.

Expected runtime output:
```text
PASS subtotal=250, express=false, total=290
PASS subtotal=499, express=false, total=539
PASS subtotal=500, express=false, total=500
PASS subtotal=500, express=true, total=560
PASS subtotal=750, express=true, total=810
5/5 tests passed
```

Source: https://github.com/morluto/rea
CLI documentation: https://github.com/morluto/rea/blob/main/docs/getting-started/cli.md

Do not upload complete raw Evidence by default; it can contain local paths and source data. The project source here is original and does not contain private information.
