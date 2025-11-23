import random
import string
import time

from inventory import Inventory
from inventory_phase3 import InventoryPhase3

def random_sku(i: int) -> str:
    return f"SKU{i:06d}"


def random_name() -> str:
    letters = string.ascii_uppercase
    return "Item " + "".join(random.choice(letters) for _ in range(5))


def random_category() -> str:
    return random.choice(["Electronics", "Furniture", "Clothing", "Grocery", "Accessories"])


def random_price() -> float:
    return round(random.uniform(5.0, 2000.0), 2)


def random_quantity() -> int:
    return random.randint(1, 500)


def load_inventory(inv, n_items: int) -> None:
    for i in range(n_items):
        inv.add_product(
            random_sku(i),
            random_name(),
            random_category(),
            random_price(),
            random_quantity(),
        )


def benchmark(n_items_list, n_queries: int = 1000) -> None:
    random.seed(42)

    print("Benchmark results")
    print("=================")

    for n_items in n_items_list:
        print()
        print(f"Data size: {n_items}")

        # Phase 2 inventory (list-based price index)
        inv_list = Inventory()
        start = time.perf_counter()
        load_inventory(inv_list, n_items)
        end = time.perf_counter()
        build_time_list = end - start

        # Phase 3 inventory (Treap-based price index)
        inv_treap = InventoryPhase3()
        start = time.perf_counter()
        load_inventory(inv_treap, n_items)
        end = time.perf_counter()
        build_time_treap = end - start

        # Price range queries
        ranges = [
            (10.0, 50.0),
            (50.0, 150.0),
            (150.0, 500.0),
            (500.0, 1000.0),
        ]

        def run_queries(inv):
            q_start = time.perf_counter()
            for _ in range(n_queries):
                low, high = random.choice(ranges)
                inv.get_by_price_range(low, high)
            q_end = time.perf_counter()
            return q_end - q_start

        query_time_list = run_queries(inv_list)
        query_time_treap = run_queries(inv_treap)

        print(f"Build time (list-based):   {build_time_list:.4f} seconds")
        print(f"Build time (treap-based):  {build_time_treap:.4f} seconds")
        print(f"Range queries (list-based):  {query_time_list:.4f} seconds for {n_queries}")
        print(f"Range queries (treap-based): {query_time_treap:.4f} seconds for {n_queries}")


if __name__ == "__main__":
    sizes = [1_000, 10_000, 50_000]
    benchmark(sizes, n_queries=2_000)
