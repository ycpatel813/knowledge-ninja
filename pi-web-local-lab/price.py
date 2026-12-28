def basket_total(unit_price: int, quantity: int) -> int:
    """Calculate a synthetic item's order total."""
    return unit_price * quantity


if __name__ == "__main__":
    print(basket_total(120, 3))
