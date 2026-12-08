import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from shelf import bulk_discount, with_tax  # noqa: E402


class PricingTest(unittest.TestCase):
    def test_with_tax_whole_cents(self):
        self.assertEqual(with_tax(1000, 1000), 1100)

    def test_zero_tax(self):
        self.assertEqual(with_tax(1234, 0), 1234)

    def test_bulk_discount_tiers(self):
        self.assertEqual([bulk_discount(1000, q) for q in (5, 50, 500)], [1000, 950, 900])

    def test_bulk_discount_starts_at_10(self):
        self.assertEqual((bulk_discount(1000, 9), bulk_discount(1000, 10)), (1000, 950))

    def test_bulk_discount_starts_at_100(self):
        self.assertEqual((bulk_discount(1000, 99), bulk_discount(1000, 100)), (950, 900))


if __name__ == "__main__":
    unittest.main()
