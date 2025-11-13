from inventory import Inventory


def load_sample_data(inv: Inventory) -> None:
    inv.add_product("SKU001", "Laptop Pro", "Electronics", 999.99, 10)
    inv.add_product("SKU002", "Laptop Air", "Electronics", 799.99, 6)
    inv.add_product("SKU003", "Wireless Mouse", "Accessories", 29.99, 50)
    inv.add_product("SKU004", "Office Chair", "Furniture", 199.99, 4)
    inv.add_product("SKU005", "Standing Desk", "Furniture", 399.99, 3)
    inv.add_product("SKU006", "Monitor 24", "Electronics", 149.99, 15)
    inv.add_product("SKU007", "Mechanical Keyboard", "Accessories", 89.99, 20)
    inv.add_product("SKU008", "USB C Cable", "Accessories", 9.99, 120)


def demo_initial_inventory(inv: Inventory) -> None:
    print("================================")
    print("Initial inventory contents")
    print("================================")
    for product in inv.all_products():
        print(inv.pretty_print_product(product))
    print()


def demo_category_query(inv: Inventory) -> None:
    print("================================")
    print("Category query example")
    print("Category Furniture")
    print("================================")
    furniture = inv.get_by_category("Furniture")
    for product in furniture:
        print(inv.pretty_print_product(product))
    print()


def demo_price_range_query(inv: Inventory) -> None:
    print("================================")
    print("Price range query example")
    print("Price from 50 to 250")
    print("================================")
    in_range = inv.get_by_price_range(50.0, 250.0)
    for product in in_range:
        print(inv.pretty_print_product(product))
    print()


def demo_updates(inv: Inventory) -> None:
    print("================================")
    print("Update price and quantity")
    print("================================")

    print("Before update")
    product = inv.get_by_sku("SKU002")
    if product:
        print(inv.pretty_print_product(product))

    inv.update_price("SKU002", 749.99)
    inv.update_quantity("SKU002", 3)

    print("After update")
    product = inv.get_by_sku("SKU002")
    if product:
        print(inv.pretty_print_product(product))
    print()

    print("After update price range query again")
    in_range = inv.get_by_price_range(700.0, 800.0)
    for product in in_range:
        print(inv.pretty_print_product(product))
    print()


def demo_low_stock(inv: Inventory) -> None:
    print("================================")
    print("Low stock report")
    print("================================")
    low_items = inv.get_low_stock_items(limit=3)
    for product in low_items:
        print(inv.pretty_print_product(product))
    print()


def demo_delete(inv: Inventory) -> None:
    print("================================")
    print("Delete product example")
    print("Remove SKU004 Office Chair")
    print("================================")
    inv.remove_product("SKU004")
    print("All products after delete")
    for product in inv.all_products():
        print(inv.pretty_print_product(product))
    print()


def run_all_demos() -> None:
    inv = Inventory()
    load_sample_data(inv)
    demo_initial_inventory(inv)
    demo_category_query(inv)
    demo_price_range_query(inv)
    demo_updates(inv)
    demo_low_stock(inv)
    demo_delete(inv)


if __name__ == "__main__":
    run_all_demos()
