import time
from dataclasses import dataclass


class OutOfStock(Exception):
    pass


class UnknownItem(KeyError):
    pass


@dataclass
class Item:
    sku: str
    name: str
    price_cents: int
    qty: int = 0
    reserved: int = 0

    @property
    def available(self):
        return self.qty - self.reserved


class Inventory:
    def __init__(self, clock=time.time):
        self._items = {}
        self._clock = clock
        self.log = []

    def _record(self, action, sku, n):
        self.log.append((self._clock(), action, sku, n))

    def add(self, sku, name, price_cents, qty=0):
        if price_cents < 0:
            raise ValueError("price must not be negative")
        if sku in self._items:
            self._items[sku].qty += qty
        else:
            self._items[sku] = Item(sku, name, price_cents, qty)
        self._record("add", sku, qty)

    def get(self, sku):
        try:
            return self._items[sku]
        except KeyError:
            raise UnknownItem(sku)

    def reserve(self, sku, n):
        item = self.get(sku)
        if n <= 0:
            raise ValueError("reserve a positive quantity")
        if n > item.available:
            raise OutOfStock(sku)
        item.reserved += n
        self._record("reserve", sku, n)

    def release(self, sku, n):
        item = self.get(sku)
        if n > item.reserved:
            raise ValueError("cannot release more than is reserved")
        item.reserved -= n
        self._record("release", sku, n)

    def ship(self, sku, n):
        item = self.get(sku)
        if n > item.reserved:
            raise ValueError("can only ship reserved stock")
        item.reserved -= n
        item.qty -= n
        self._record("ship", sku, n)

    def low_stock(self, threshold):
        return sorted(sku for sku, item in self._items.items() if item.available <= threshold)

    def stock_value_cents(self):
        return sum(item.price_cents * item.qty for item in self._items.values())
