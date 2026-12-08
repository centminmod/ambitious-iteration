import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from shelf import Inventory, OutOfStock, UnknownItem  # noqa: E402


def stocked(qty=5):
    inv = Inventory(clock=lambda: 0)
    inv.add("A1", "Anvil", 1000, qty)
    return inv


class InventoryTest(unittest.TestCase):
    def test_add_new_item_is_retrievable(self):
        inv = stocked(3)
        self.assertEqual((inv.get("A1").name, inv.get("A1").qty), ("Anvil", 3))

    def test_add_existing_sku_increases_qty(self):
        inv = stocked(3)
        inv.add("A1", "Anvil", 1000, 4)
        self.assertEqual(inv.get("A1").qty, 7)

    def test_add_rejects_negative_price(self):
        with self.assertRaises(ValueError):
            Inventory().add("B1", "Bolt", -1)

    def test_reserve_reduces_available(self):
        inv = stocked(5)
        inv.reserve("A1", 2)
        self.assertEqual(inv.get("A1").available, 3)

    def test_reserve_cannot_oversell_reserved_stock(self):
        inv = stocked(5)
        inv.reserve("A1", 3)
        with self.assertRaises(OutOfStock):
            inv.reserve("A1", 3)

    def test_reserve_rejects_nonpositive(self):
        with self.assertRaises(ValueError):
            stocked().reserve("A1", 0)

    def test_release_returns_stock(self):
        inv = stocked(5)
        inv.reserve("A1", 4)
        inv.release("A1", 3)
        self.assertEqual(inv.get("A1").available, 4)

    def test_release_more_than_reserved_raises(self):
        inv = stocked(5)
        inv.reserve("A1", 1)
        with self.assertRaises(ValueError):
            inv.release("A1", 2)

    def test_ship_removes_qty_and_reservation(self):
        inv = stocked(5)
        inv.reserve("A1", 2)
        inv.ship("A1", 2)
        item = inv.get("A1")
        self.assertEqual((item.qty, item.reserved, item.available), (3, 0, 3))

    def test_ship_more_than_reserved_raises(self):
        with self.assertRaises(ValueError):
            stocked().ship("A1", 1)

    def test_get_unknown_raises(self):
        with self.assertRaises(UnknownItem):
            Inventory().get("nope")

    def test_low_stock_counts_reserved_units(self):
        inv = stocked(5)
        inv.add("B1", "Bolt", 10, 50)
        inv.reserve("A1", 4)
        self.assertEqual(inv.low_stock(1), ["A1"])

    def test_low_stock_is_sorted(self):
        inv = Inventory()
        for sku in ["C", "A", "B"]:
            inv.add(sku, sku, 1, 0)
        self.assertEqual(inv.low_stock(0), ["A", "B", "C"])

    def test_stock_value(self):
        inv = stocked(3)
        inv.add("B1", "Bolt", 25, 4)
        self.assertEqual(inv.stock_value_cents(), 3100)


if __name__ == "__main__":
    unittest.main()
