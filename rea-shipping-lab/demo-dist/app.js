function calculateShipping(subtotal, express) {
  const base = subtotal >= 500 ? 0 : 40;
  return base + (express ? 60 : 0);
}
function orderTotal(subtotal, express = false) {
  return subtotal + calculateShipping(subtotal, express);
}
module.exports = { orderTotal };
if (require.main === module) console.log(orderTotal(250), orderTotal(500), orderTotal(500, true));
