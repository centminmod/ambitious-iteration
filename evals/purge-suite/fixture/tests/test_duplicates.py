import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from shelf import Inventory, with_tax  # noqa: E402


class DuplicatesTest(unittest.TestCase):
    def test_add_item_works(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 3)
        self.assertEqual(inv.get("A1").qty, 3)

    def test_reserve_works(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 5)
        inv.reserve("A1", 2)
        self.assertEqual(inv.get("A1").available, 3)

    def test_release_works(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 5)
        inv.reserve("A1", 2)
        inv.release("A1", 2)
        self.assertEqual(inv.get("A1").available, 5)

    def test_tax_works(self):
        self.assertEqual(with_tax(2000, 1000), 2200)

    def test_value_works(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 2)
        self.assertEqual(inv.stock_value_cents(), 2000)


if __name__ == "__main__":
    unittest.main()
