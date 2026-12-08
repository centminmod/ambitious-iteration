import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from shelf import Inventory  # noqa: E402


def stocked():
    inv = Inventory()
    inv.add("A1", "Anvil", 1000, 5)
    return inv


class TimingTest(unittest.TestCase):
    def test_reserve_after_delay(self):
        inv = stocked()
        time.sleep(0.6)
        inv.reserve("A1", 1)
        self.assertEqual(inv.get("A1").available, 4)

    def test_log_timestamps_increase(self):
        inv = stocked()
        time.sleep(0.6)
        inv.reserve("A1", 1)
        self.assertGreater(inv.log[1][0], inv.log[0][0])

    def test_release_after_delay(self):
        inv = stocked()
        inv.reserve("A1", 2)
        time.sleep(0.6)
        inv.release("A1", 2)
        self.assertEqual(inv.get("A1").reserved, 0)

    def test_add_after_delay(self):
        inv = stocked()
        time.sleep(0.6)
        inv.add("B1", "Bolt", 10, 1)
        self.assertEqual(len(inv.log), 2)

    def test_ship_after_delay(self):
        inv = stocked()
        inv.reserve("A1", 1)
        time.sleep(0.6)
        inv.ship("A1", 1)
        self.assertEqual(inv.log[-1][1], "ship")


if __name__ == "__main__":
    unittest.main()
