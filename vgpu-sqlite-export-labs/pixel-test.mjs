import { init, effect, target } from 'vgpu/node';
import { prepareShader } from '@vgpu/wgsl/prepare';
import assert from 'node:assert/strict';
const wrong = process.argv.includes('--wrong');
const gpu = await init();
try {
  const color = wrong ? '0.0, 0.0, 1.0, 1.0' : '0.0, 1.0, 0.0, 1.0';
  const shader = prepareShader(`@fragment fn main() -> @location(0) vec4f { return vec4f(${color}); }`);
  const out = target(gpu, {size: [16, 16], format: 'rgba8unorm'});
  effect(gpu, shader).draw(out);
  const bytes = await out.color.read({mipLevel: 0, region: 'all'});
  const pixel = Array.from(bytes.slice(0, 4));
  console.log('RGBA:', JSON.stringify(pixel));
  assert.deepEqual(pixel, [0,255,0,255]);
  console.log('PASS: Green pixel verified');
} finally { gpu.dispose(); }
