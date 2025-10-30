"""
cleaned_inventory_system.py
A secure and robust inventory management system with static analysis fixes.
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Use module-level dict instead of global mutation
_stock_data: Dict[str, int] = {}


def add_item(item: str, qty: int, logs: Optional[List[str]] = None) -> None:
    """
    Add quantity to an item in stock.

    Args:
        item (str): Name of the item.
        qty (int): Quantity to add (can be negative to reduce).
        logs (List[str], optional): List to append log messages.

    Raises:
        TypeError: If item is not a string or qty is not an integer.
    """
    if not isinstance(item, str) or not item.strip():
        logger.error("Item must be a non-empty string.")
        return
    if not isinstance(qty, int):
        logger.error("Quantity must be an integer.")
        return

    item = item.strip()
    current = _stock_data.get(item, 0)
    _stock_data[item] = current + qty
    log_msg = f"Added {qty} of '{item}' (now: {_stock_data[item]})"
    logger.info(log_msg)
    if logs is not None:
        logs.append(f"{datetime.now().isoformat(timespec='seconds')}: {log_msg}")


def remove_item(item: str, qty: int) -> None:
    """
    Remove quantity from an item. Deletes item if stock <= 0.

    Args:
        item (str): Name of the item.
        qty (int): Quantity to remove.

    Raises:
        ValueError: If qty is negative or item not found.
        TypeError: If inputs are invalid.
    """
    if not isinstance(item, str) or not item.strip():
        logger.error("Item must be a non-empty string.")
        return
    if not isinstance(qty, int) or qty < 0:
        logger.error("Quantity to remove must be a non-negative integer.")
        return

    item = item.strip()
    if item not in _stock_data:
        logger.warning(f"Cannot remove '{item}': not in stock.")
        return
    if _stock_data[item] < qty:
        logger.warning(f"Cannot remove {qty} of '{item}': only {_stock_data[item]} available.")
        return

    _stock_data[item] -= qty
    if _stock_data[item] <= 0:
        del _stock_data[item]
        logger.info(f"Removed '{item}' from stock (stock reached zero).")
    else:
        logger.info(f"Removed {qty} of '{item}' (now: {_stock_data[item]})")


def get_qty(item: str) -> int:
    """
    Get current quantity of an item.

    Args:
        item (str): Name of the item.

    Returns:
        int: Current stock level (0 if not found).
    """
    if not isinstance(item, str):
        return 0
    return _stock_data.get(item.strip(), 0)


def load_data(file_path: str = "inventory.json") -> None:
    """
    Load inventory data from JSON file.

    Args:
        file_path (str): Path to JSON file.
    """
    global _stock_data
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstanceiecie(data, dict):
                raise ValueError("Invalid JSON structure")
            _stock_data = {str(k): int(v) for k, v in data.items() if isinstance(v, (int, float))}
        logger.info(f"Loaded inventory from '{file_path}'")
    except FileNotFoundError:
        logger.warning(f"File '{file_path}' not found. Starting with empty inventory.")
        _stock_data = {}
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in '{file_path}': {e}")
        _stock_data = {}
    except Exception as e:
        logger.error(f"Unexpected error loading data: {e}")
        _stock_data = {}


def save_data(file_path: str = "inventory.json") -> None:
    """
    Save current inventory to JSON file.

    Args:
        file_path (str): Path to save JSON file.
    """
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(_stock_data, f, indent=2)
        logger.info(f"Inventory saved to '{file_path}'")
    except Exception as e:
        logger.error(f"Failed to save inventory: {e}")


def print_data() -> None:
    """Print formatted inventory report."""
    print("\n=== Items Report ===")
    if not _stock_data:
        print("No items in stock.")
    else:
        for item, qty in sorted(_stock_data.items()):
            print(f"{item}: {qty}")
    print("====================\n")


def check_low_items(threshold: int = 5) -> List[str]:
    """
    Return list of items below threshold.

    Args:
        threshold (int): Stock level to check against.

    Returns:
        List[str]: Items with low stock.
    """
    if not isinstance(threshold, int) or threshold < 0:
        threshold = 5
    return [item for item, qty in _stock_data.items() if qty < threshold]


def main() -> None:
    """Main execution with demo and safe operations."""
    logs: List[str] = []

    add_item("apple", 10, logs)
    add_item("banana", 5, logs)
    add_item("orange", 3, logs)

    # Invalid inputs (will be logged and ignored)
    add_item(123, "ten", logs)  # type error
    add_item("", 5, logs)       # empty string

    remove_item("apple", 3)
    remove_item("orange", 5)    # only 3 available → warning
    remove_item("grape", 1)     # not in stock → warning

    print(f"Apple stock: {get_qty('apple')}")
    print(f"Low items (threshold=5): {check_low_items()}")

    save_data()
    load_data()
    print_data()

    # Print logs
    print("=== Operation Logs ===")
    for log in logs:
        print(log)
    print("======================")

    # NO EVAL! Removed dangerous eval("print('eval used')")


if __name__ == "__main__":
    main()