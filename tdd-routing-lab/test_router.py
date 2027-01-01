import unittest
from router import route


class RoutingTests(unittest.TestCase):
    def test_normal_routes_to_general(self):
        self.assertEqual(route("normal"), "general")

    def test_priority_is_case_and_space_insensitive(self):
        self.assertEqual(route(" URGENT "), "on-call")
        self.assertEqual(route(" Normal "), "general")

    def test_unknown_priority_is_rejected(self):
        with self.assertRaises(ValueError):
            route("unknown")

    def test_urgent_routes_to_on_call(self):
        self.assertEqual(route("urgent"), "on-call")


if __name__ == "__main__":
    unittest.main()
