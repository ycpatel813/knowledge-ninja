import { Context } from '@deepseek-ai/cordis';
import assert from 'node:assert/strict';
const ctx = new Context();
let active = 0;
let ready;
const mounted = new Promise(resolve => { ready = resolve; });
const worker = ctx.plugin((child) => {
  child.effect(() => {
    active++;
    console.log('Worker mounted:', active);
    ready();
    return () => {
      active--;
      console.log('Worker disposed:', active);
    };
  });
});
await mounted;
assert.equal(active, 1);
await worker.dispose();
assert.equal(active, 0);
console.log('PASS: no worker resource remains');
