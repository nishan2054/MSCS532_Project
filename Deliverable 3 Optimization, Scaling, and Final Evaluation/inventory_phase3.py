import random
import heapq
from dataclasses import dataclass
from typing import Optional, Tuple, List, Dict, Set


@dataclass
class Product:
    sku: str
    name: str
    category: str
    price: float
    quantity: int


class TreapNode:
    def __init__(self, key: Tuple[float, str]):
        # key is (price, sku)
        self.key = key
        self.priority = random.random()
        self.left: Optional["TreapNode"] = None
        self.right: Optional["TreapNode"] = None


class Treap:
    def __init__(self):
        self.root: Optional[TreapNode] = None

    def rotate_right(self, y: TreapNode) -> TreapNode:
        x = y.left
        y.left = x.right
        x.right = y
        return x

    def rotate_left(self, x: TreapNode) -> TreapNode:
        y = x.right
        x.right = y.left
        y.left = x
        return y

    def _insert(self, root: Optional[TreapNode], key: Tuple[float, str]) -> TreapNode:
        if root is None:
            return TreapNode(key)

        if key < root.key:
            root.left = self._insert(root.left, key)
            if root.left.priority < root.priority:
                root = self.rotate_right(root)
        elif key > root.key:
            root.right = self._insert(root.right, key)
            if root.right.priority < root.priority:
                root = self.rotate_left(root)
        else:
            # key already exists, no change
            return root

        return root

    def insert(self, key: Tuple[float, str]) -> None:
        self.root = self._insert(self.root, key)

    def _delete(self, root: Optional[TreapNode], key: Tuple[float, str]) -> Optional[TreapNode]:
        if root is None:
            return None

        if key < root.key:
            root.left = self._delete(root.left, key)
        elif key > root.key:
            root.right = self._delete(root.right, key)
        else:
            # found the node to delete
            if root.left is None and root.right is None:
                return None
            elif root.left is None:
                root = self.rotate_left(root)
                root.left = self._delete(root.left, key)
            elif root.right is None:
                root = self.rotate_right(root)
                root.right = self._delete(root.right, key)
            else:
                # choose rotation direction based on priorities
                if root.left.priority < root.right.priority:
                    root = self.rotate_right(root)
                    root.right = self._delete(root.right, key)
                else:
                    root = self.rotate_left(root)
                    root.left = self._delete(root.left, key)
        return root

    def delete(self, key: Tuple[float, str]) -> None:
        self.root = self._delete(self.root, key)

    def _range_query(
        self,
        node: Optional[TreapNode],
        low: Tuple[float, str],
        high: Tuple[float, str],
        result: List[Tuple[float, str]],
    ) -> None:
        if node is None:
            return

        if low <= node.key <= high:
            self._range_query(node.left, low, high, result)
            result.append(node.key)
            self._range_query(node.right, low, high, result)
        elif node.key < low:
            self._range_query(node.right, low, high, result)
        else:
            self._range_query(node.left, low, high, result)

    def range_query(self, low_price: float, high_price: float) -> List[Tuple[float, str]]:
        result: List[Tuple[float, str]] = []
        low_key = (low_price, "")
        high_key = (high_price, "\uffff")
        self._range_query(self.root, low_key, high_key, result)
        return result


class InventoryPhase3:
    """
    Optimized inventory:
    - SKU dictionary for O(1) lookup
    - Category index (dict -> set of SKUs)
    - Price index using a Treap (expected O(log n) insert, delete, range)
    - Low stock heap for quick access to low quantity items
    """

    def __init__(self) -> None:
        self.products: Dict[str, Product] = {}
        self.category_index: Dict[str, Set[str]] = {}
        self.price_index = Treap()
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
        self.price_index.insert((product.price, product.sku))

    def _remove_from_price_index(self, product: Product) -> None:
        self.price_index.delete((product.price, product.sku))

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
        self._remove_from_price_index(product)
        product.price = new_price
        self._add_to_price_index(product)

    def update_quantity(self, sku: str, new_quantity: int) -> None:
        product = self.products.get(sku)
        if product is None:
            raise KeyError(f"No product with sku {sku}")
        product.quantity = new_quantity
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
        pairs = self.price_index.range_query(min_price, max_price)
        result: List[Product] = []
        for price, sku in pairs:
            product = self.products.get(sku)
            if product is not None:
                result.append(product)
        return result

    def get_low_stock_items(self, limit: int = 5) -> List[Product]:
        """
        Return up to 'limit' items with lowest quantity.
        Ignores outdated heap entries.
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
