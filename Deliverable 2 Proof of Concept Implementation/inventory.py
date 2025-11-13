from bisect import bisect_left, bisect_right, insort
import heapq
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple, Optional


@dataclass
class Product:
    sku: str
    name: str
    category: str
    price: float
    quantity: int


class Inventory:
    """
    Inventory class that maintains
    sku to product
    category to sku set
    price index as sorted list of (price, sku)
    low stock heap as (quantity, sku)
    """

    def __init__(self) -> None:
        self.products: Dict[str, Product] = {}
        self.category_index: Dict[str, Set[str]] = {}
        self.price_index: List[Tuple[float, str]] = []
        self.low_stock_heap: List[Tuple[int, str]] = []

    # internal helpers

    def _add_to_category_index(self, product: Product) -> None:
        bucket = self.category_index.setdefault(product.category, set())
        bucket.add(product.sku)

    def _remove_from_category_index(self, product: Product) -> None:
        bucket = self.category_index.get(product.category)
        if bucket is not None:
            bucket.discard(product.sku)
            if not bucket:
                self.category_index.pop(product.category, None)

    def _add_to_price_index(self, product: Product) -> None:
        pair = (product.price, product.sku)
        insort(self.price_index, pair)

    def _remove_from_price_index(self, product: Product) -> None:
        # linear scan to remove the first match
        target_price = product.price
        target_sku = product.sku
        index_to_remove: Optional[int] = None
        for i, (price, sku) in enumerate(self.price_index):
            if price == target_price and sku == target_sku:
                index_to_remove = i
                break
        if index_to_remove is not None:
            self.price_index.pop(index_to_remove)

    def _add_to_heap(self, product: Product) -> None:
        heapq.heappush(self.low_stock_heap, (product.quantity, product.sku))

    # public interface

    def add_product(
        self,
        sku: str,
        name: str,
        category: str,
        price: float,
        quantity: int,
    ) -> None:
        if sku in self.products:
            raise ValueError(f"Product with sku {sku} already exists")
        product = Product(
            sku=sku,
            name=name,
            category=category,
            price=price,
            quantity=quantity,
        )
        self.products[sku] = product
        self._add_to_category_index(product)
        self._add_to_price_index(product)
        self._add_to_heap(product)

    def remove_product(self, sku: str) -> None:
        product = self.products.pop(sku, None)
        if product is None:
            return
        self._remove_from_category_index(product)
        self._remove_from_price_index(product)
        # heap entries for this sku will be ignored when read

    def update_price(self, sku: str, new_price: float) -> None:
        product = self.products.get(sku)
        if product is None:
            raise KeyError(f"No product with sku {sku}")
        # remove old entry from price index
        self._remove_from_price_index(product)
        product.price = new_price
        self._add_to_price_index(product)

    def update_quantity(self, sku: str, new_quantity: int) -> None:
        product = self.products.get(sku)
        if product is None:
            raise KeyError(f"No product with sku {sku}")
        product.quantity = new_quantity
        # push new value to heap
        self._add_to_heap(product)

    def change_category(self, sku: str, new_category: str) -> None:
        product = self.products.get(sku)
        if product is None:
            raise KeyError(f"No product with sku {sku}")
        self._remove_from_category_index(product)
        product.category = new_category
        self._add_to_category_index(product)

    def get_by_sku(self, sku: str) -> Optional[Product]:
        return self.products.get(sku)

    def get_by_category(self, category: str) -> List[Product]:
        result: List[Product] = []
        skus = self.category_index.get(category, set())
        for sku in skus:
            product = self.products.get(sku)
            if product is not None:
                result.append(product)
        return result

    def get_by_price_range(
        self,
        min_price: float,
        max_price: float,
    ) -> List[Product]:
        if min_price > max_price:
            return []
        # left bound for min price
        left = bisect_left(self.price_index, (min_price, ""))
        # right bound for max price
        right = bisect_right(self.price_index, (max_price, "\uffff"))
        result: List[Product] = []
        for price, sku in self.price_index[left:right]:
            product = self.products.get(sku)
            if product is not None:
                result.append(product)
        return result

    def get_low_stock_items(self, limit: int = 5) -> List[Product]:
        """
        Return up to limit items with lowest quantity
        Ignores outdated heap entries
        """
        result: List[Product] = []
        seen: Set[str] = set()
        while self.low_stock_heap and len(result) < limit:
            quantity, sku = heapq.heappop(self.low_stock_heap)
            if sku in seen:
                continue
            product = self.products.get(sku)
            if product is None:
                continue
            if product.quantity != quantity:
                # outdated entry
                continue
            result.append(product)
            seen.add(sku)
        # push entries back so heap remains filled
        for product in result:
            self._add_to_heap(product)
        return result

    def all_products(self) -> List[Product]:
        return list(self.products.values())

    def pretty_print_product(self, product: Product) -> str:
        return (
            f"SKU {product.sku} "
            f"Name {product.name} "
            f"Category {product.category} "
            f"Price {product.price:.2f} "
            f"Quantity {product.quantity}"
        )
