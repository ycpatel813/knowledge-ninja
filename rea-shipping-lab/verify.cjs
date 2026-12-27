const assert = require('node:assert/strict');
const {orderTotal} = require('./demo-dist/app.js');
const cases = [[250,false,290],[499,false,539],[500,false,500],[500,true,560],[750,true,810]];
for(const [subtotal,express,expected] of cases){
  const actual=orderTotal(subtotal,express);
  assert.equal(actual,expected);
  console.log(`PASS subtotal=${subtotal}, express=${express}, total=${actual}`);
}
console.log(`${cases.length}/${cases.length} tests passed`);
