import { chromium, type Browser, type Page } from "playwright";
import type { Tool } from "./types.js";

let browser: Browser | undefined;
let page: Page | undefined;

function allowed(url: string): boolean {
  const domains = (process.env.BROWSER_ALLOWED_DOMAINS ?? "localhost,127.0.0.1")
    .split(",")
    .map((domain) => domain.trim().toLowerCase())
    .filter(Boolean);

  if (domains.includes("*")) return true;
  const hostname = new URL(url).hostname.toLowerCase();
  return domains.some((domain) => hostname === domain || hostname.endsWith(`.${domain}`));
}

async function getPage(): Promise<Page> {
  if (!browser) {
    browser = await chromium.launch({
      headless: process.env.BROWSER_HEADLESS !== "false",
    });
  }

  page ??= await browser.newPage();
  return page;
}

export const browserTools: Tool[] = [
  {
    name: "browser_open",
    description: "Open an allowed URL in the browser. Input: { url: string }.",
    parameters: {
      type: "object",
      required: ["url"],
      properties: { url: { type: "string" } },
    },
    async run(input) {
      const url = String(input.url ?? "");
      if (!/^https?:\/\//i.test(url)) {
        return { name: "browser_open", ok: false, output: "Only http and https URLs are supported." };
      }
      if (!allowed(url)) {
        return { name: "browser_open", ok: false, output: "This domain is not in BROWSER_ALLOWED_DOMAINS." };
      }

      const currentPage = await getPage();
      await currentPage.goto(url, { waitUntil: "domcontentloaded", timeout: 30_000 });
      return { name: "browser_open", ok: true, output: `Opened ${currentPage.url()}\n${await currentPage.title()}` };
    },
  },
  {
    name: "browser_snapshot",
    description: "Read visible text from the current browser page. Input: {}.",
    parameters: { type: "object", properties: {} },
    async run() {
      if (!page) return { name: "browser_snapshot", ok: false, output: "No browser page is open." };
      return { name: "browser_snapshot", ok: true, output: (await page.locator("body").innerText()).slice(0, 20_000) };
    },
  },
  {
    name: "browser_click",
    description: "Click a visible element using a Playwright text or CSS selector. Input: { selector: string }.",
    parameters: { type: "object", required: ["selector"], properties: { selector: { type: "string" } } },
    async run(input) {
      if (!page) return { name: "browser_click", ok: false, output: "No browser page is open." };
      await page.locator(String(input.selector)).first().click({ timeout: 15_000 });
      return { name: "browser_click", ok: true, output: `Clicked ${String(input.selector)}` };
    },
  },
  {
    name: "browser_type",
    description: "Fill a form field. Input: { selector: string, text: string }.",
    parameters: {
      type: "object",
      required: ["selector", "text"],
      properties: { selector: { type: "string" }, text: { type: "string" } },
    },
    async run(input) {
      if (!page) return { name: "browser_type", ok: false, output: "No browser page is open." };
      await page.locator(String(input.selector)).first().fill(String(input.text ?? ""), { timeout: 15_000 });
      return { name: "browser_type", ok: true, output: `Filled ${String(input.selector)}` };
    },
  },
  {
    name: "browser_close",
    description: "Close the browser session. Input: {}.",
    parameters: { type: "object", properties: {} },
    async run() {
      await browser?.close();
      browser = undefined;
      page = undefined;
      return { name: "browser_close", ok: true, output: "Browser closed." };
    },
  },
];
