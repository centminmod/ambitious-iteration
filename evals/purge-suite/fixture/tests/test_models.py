import dataclasses
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from shelf import Inventory, Item, with_tax  # noqa: E402


class ModelsTest(unittest.TestCase):
    def test_item_has_sku(self):
        self.assertTrue(hasattr(Item("A", "a", 1), "sku"))

    def test_item_has_name(self):
        self.assertTrue(hasattr(Item("A", "a", 1), "name"))

    def test_item_is_dataclass(self):
        self.assertTrue(dataclasses.is_dataclass(Item))

    def test_inventory_starts_with_empty_items_dict(self):
        self.assertEqual(Inventory()._items, {})

    def test_item_reserved_defaults_to_zero(self):
        self.assertEqual(Item("A", "a", 1).reserved, 0)

    def test_pricing_smoke(self):
        self.assertEqual(with_tax(5, 1000), 6)


if __name__ == "__main__":
    unittest.main()
