import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from shelf import Inventory  # noqa: E402


class MocksTest(unittest.TestCase):
    def test_add_calls_record_once(self):
        with mock.patch.object(Inventory, "_record") as rec:
            Inventory().add("A1", "Anvil", 1000, 5)
        rec.assert_called_once_with("add", "A1", 5)

    def test_reserve_calls_get(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 5)
        with mock.patch.object(Inventory, "get", wraps=inv.get) as get:
            inv.reserve("A1", 1)
        get.assert_called_once_with("A1")

    def test_release_calls_record_with_args(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 5)
        inv.reserve("A1", 2)
        with mock.patch.object(Inventory, "_record") as rec:
            inv.release("A1", 2)
        rec.assert_called_once_with("release", "A1", 2)

    def test_ship_calls_record(self):
        inv = Inventory()
        inv.add("A1", "Anvil", 1000, 5)
        inv.reserve("A1", 1)
        with mock.patch.object(Inventory, "_record") as rec:
            inv.ship("A1", 1)
        self.assertEqual(rec.call_count, 1)

    def test_get_uses_items_dict(self):
        inv = Inventory()
        inv._items = mock.MagicMock()
        inv.get("A1")
        inv._items.__getitem__.assert_called_once_with("A1")


if __name__ == "__main__":
    unittest.main()
