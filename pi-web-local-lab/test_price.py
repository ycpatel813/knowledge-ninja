import unittest
from price import basket_total

class TestBasketTotal(unittest.TestCase):
    def test_original(self):
        self.assertEqual(basket_total(120, 3), 360)
    def test_updated(self):
        self.assertEqual(basket_total(120, 4), 480)

if __name__ == "__main__":
    unittest.main()
