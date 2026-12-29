export const name = "kn-demo";
export function apply(ctx) {
  console.log("KN_DEMO_PLUGIN_LOADED");
  ctx.effect(() => () => console.log("KN_DEMO_PLUGIN_DISPOSED"));
}
