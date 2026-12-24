# UI/UX Pro Max practical: Parcel Pulse

An original, dependency-free HTML/CSS/JS dashboard with fictional shipment data. The before and after versions share identical HTML and logic; only the stylesheet changes. The design system was generated from the actual project-local UI/UX Pro Max skill, version 2.15.0 (24 December 2026).

Official project: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (MIT)
CLI: https://www.npmjs.com/package/ui-ux-pro-max-cli/v/2.15.0

## 1. Run the dashboard

Open `demo/index.html` directly in a browser. Add `?theme=before` to the URL for the baseline (e.g. `file:///.../index.html?theme=before`). The default is the improved design. No network, account, API key, or external assets needed.

Alternatively:
```bash
cd demo
python -m http.server 8000 --bind 127.0.0.1
```
Open http://127.0.0.1:8000/ (after) or http://127.0.0.1:8000/?theme=before (before).

## 2. Install the skill locally

Requirements: supported Node.js + npm (tested Node v24.24.0, npm 11.21.3), Python 3 (tested 3.12.16). Use a fresh project directory (not a global installation). Inspect the official repository and CLI package before use.
```bash
npm install --ignore-scripts --save-exact ui-ux-pro-max-cli@2.15.0
cd demo
npx uipro --version
npx uipro init --ai codex --offline
```

The installer created `.agents/skills/ui-ux-pro-max/SKILL.md` and the local Python script under `.agents/skills/ui-ux-pro-max/scripts/search.py`. Restart a compatible coding assistant to load project skills; this tutorial ran the generator directly rather than claiming that an AI coding assistant generated the application.

## 3. Generate a design system

From demo (one line):
```bash
python .agents/skills/ui-ux-pro-max/scripts/search.py "SaaS analytics dashboard operational metrics order fulfillment" --design-system -f markdown -p "Parcel Pulse" --persist --output-dir .
```

The actual version installed supports `--persist`, `-f markdown`, `--output-dir`, and `--page`. The later README on main may document `--tokens` and `--preview`; these were not recognized in version 2.15.0. Check `--help` before following newer docs. This command generates `design-system/parcel-pulse/MASTER.md`. It recommends Data-Dense Dashboard, navy/amber semantic colors, Fira Code/Fira Sans. The recommendation also includes an Enterprise Gateway landing-page pattern; we did NOT apply this irrelevant marketing pattern to the dashboard.

Refine the design recommendations:
```bash
python .agents/skills/ui-ux-pro-max/scripts/search.py "dashboard responsive focus visibility text contrast" --domain ux -n 3
```

## 4. Apply and validate

```bash
python extract_tokens.py
```

The included original Python helper converts the generated color table into `tokens.css`. It extracts 16 variables from this version. `after.css` manually implements responsive card/grid layouts, semantic colors, focus, search/filter controls and accessible state messages. No font files downloaded; system fallback is used if Fira fonts are not installed.

The dashboard has eight fictional shipments: three delivered, three in transit, two delayed. Filter to Delayed -> 2 results. Add West -> PP-1043 only. Reset -> 8. Unknown -> empty-state message.

## 5. Test

From the project root (the folder containing package.json), the included test script uses Python Playwright:
```bash
python -m pip install playwright==1.62.0
python -m playwright install chromium
cd demo
python verify_demo.py
```
If using an installed Chromium binary, set the optional environment variable `CHROMIUM_PATH` to its executable path. Set `CAPTURE_DIR` to redirect screenshots. Browser tests verify the two versions, filtering, search, empty state, reset, exception shortcut, four viewport widths, visible focus, reduced motion, absence of JavaScript errors and five contrast pairs. These are targeted checks, not a complete WCAG audit.

## Copyright and scope
App source and synthetic data are original demo material. UI/UX Pro Max is a separate upstream MIT project; install its official published package rather than copying its data or skill files into this demo. The generated MASTER.md is reproducible from the command above; this demo uses the resulting semantic color values and original CSS implementation. No actual customer or shipment records.
