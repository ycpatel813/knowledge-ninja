import unittest
from kv_benchmark import TinyTransformer, check, generate
import numpy as np
class TestCache(unittest.TestCase):
    def test_exact_generation_and_logits(self):
        model = TinyTransformer()
        rng = np.random.default_rng(8)
        for n in (5, 32, 128):
            check(model, rng.integers(64, size=n).tolist(), 6)
    def test_prefill_and_single_step(self):
        model = TinyTransformer()
        x = [1, 2, 3, 4]
        logits, cache = model.forward(x, use_cache=True)
        self.assertEqual(len(cache), 2)
        self.assertEqual(cache[0][0].shape, (4, 4, 16))
        next_id = int(logits.argmax())
        incremental, cache = model.forward([next_id], cache, True)
        full, _ = model.forward(x+[next_id])
        np.testing.assert_allclose(incremental, full, atol=3e-4, rtol=3e-4)
        self.assertEqual(cache[0][0].shape, (4, 5, 16))
if __name__ == "__main__":
    unittest.main()
