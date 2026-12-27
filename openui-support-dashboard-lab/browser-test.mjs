import chromium from "@sparticuz/chromium";
import puppeteer from "puppeteer-core";
import assert from "node:assert/strict";
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";
const browser=await puppeteer.launch({executablePath:await chromium.executablePath(),args:chromium.args,headless:true,defaultViewport:{width:1440,height:980,deviceScaleFactor:1}});
try{
 const page=await browser.newPage();const errors=[];page.on("pageerror",e=>errors.push(e.message));
 await page.goto(pathToFileURL(resolve("index.html")).href,{waitUntil:"load"});
 await page.waitForSelector(".dashboard");
 assert.equal(await page.$$eval(".metric strong",e=>e.map(x=>x.textContent).join(",")),"5,3,2");
 assert.equal(await page.$$eval("tbody tr",e=>e.length),5);
 await page.screenshot({path:"actual-ui.png"});
 await page.select("select","High");
 await page.waitForFunction(()=>document.querySelectorAll("tbody tr").length===2);
 await page.screenshot({path:"actual-high.png"});
 const click=async text=>{const b=await page.$$("button");for(const x of b){if(await x.evaluate(e=>e.textContent)===text){await x.click();return}}throw Error("missing button "+text)};
 await click("Plain text");await page.waitForSelector(".plain");await page.screenshot({path:"actual-text.png"});
 await click("Unknown component test");await page.waitForFunction(()=>document.querySelector('[data-testid="error-codes"]').textContent.includes("unknown-component"));await page.screenshot({path:"actual-error.png"});
 await click("OpenUI render");await page.waitForSelector(".dashboard");
 await click("Replay stream");await page.waitForFunction(()=>document.querySelectorAll(".metric").length>=1);await page.screenshot({path:"actual-partial.png"});await page.waitForFunction(()=>document.querySelectorAll("tbody tr").length===5);
 await page.screenshot({path:"actual-replay.png"});
 assert.deepEqual(errors,[]);
 console.log("PASS Chromium: actual 3 metrics and 5 ticket rows; high filter 2; plain-text view; unknown-component diagnostic; replay recovered; 0 page errors.");
}finally{await browser.close()}
