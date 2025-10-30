# # cleaned_inventory_system.py
# import json
# from datetime import datetime
# from typing import Dict, List, Optional


# class InventorySystem:
#     def __init__(self, file: str = "inventory.json"):
#         self.file = file
#         self.stock_data: Dict[str, int] = {}
#         self.logs: List[str] = []
#         self.load_data()

#     def add_item(self, item: str, qty: int) -> None:
#         """Add quantity to an item. Validates input types and quantity."""
#         if not isinstance(item, str) or not item.strip():
#             self._log("Error: Item must be a non-empty string")
#             return
#         if not isinstance(qty, int) or qty <= 0:
#             self._log(f"Error: Quantity must be a positive integer, got {qty}")
#             return

#         item = item.strip()
#         self.stock_data[item] = self.stock_data.get(item, 0) + qty
#         self._log(f"Added {qty} of {item}")

#     def remove_item(self, item: str, qty: int) -> None:
#         """Remove quantity from an item."""
#         if not isinstance(item, str) or not item.strip():
#             self._log("Error: Item must be a non-empty string")
#             return
#         if not isinstance(qty, int) or qty <= 0:
#             self._log(f"Error: Quantity must be positive, got {qty}")
#             return

#         item = item.strip()
#         try:
#             if item not in self.stock_data:
#                 self._log(f"Error: Cannot remove {qty} of {item} - not in stock")
#                 return
#             self.stock_data[item] -= qty
#             if self.stock_data[item] <= 0:
#                 del self.stock_data[item]
#             self._log(f"Removed {qty} of {item}")
#         except Exception as e:
#             self._log(f"Error during removal: {e}")

#     def get_qty(self, item: str) -> int:
#         """Return quantity of an item."""
#         return self.stock_data.get(item.strip(), 0) if isinstance(item, str) else 0

#     def _log(self, message: str) -> None:
#         """Internal logging with timestamp."""
#         timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#         log_entry = f"{timestamp}: {message}"
#         self.logs.append(log_entry)
#         print(log_entry)

#     def save_data(self) -> None:
#         """Save inventory to JSON file with error handling."""
#         try:
#             with open(self.file, "w") as f:
#                 json.dump(self.stock_data, f, indent=2)
#             self._log(f"Data saved to {self.file}")
#         except Exception as e:
#             self._log(f"Failed to save data: {e}")

#     def load_data(self) -> None:
#         """Load inventory from JSON file."""
#         try:
#             with open(self.file, "r") as f:
#                 data = json.load(f)
#                 if isinstance(data, dict):
#                     self.stock_data = {str(k): int(v) for k, v in data.items() if isinstance(v, int)}
#                 self._log(f"Data loaded from {self.file}")
#         except FileNotFoundError:
#             self._log(f"No existing file {self.file}, starting fresh")
#         except json.JSONDecodeError:
#             self._log(f"Corrupted JSON in {self.file}, starting fresh")
#         except Exception as e:
#             self._log(f"Error loading data: {e}")

#     def print_data(self) -> None:
#         """Print current inventory."""
#         print("\nItems Report")
#         print("-" * 30)
#         if not self.stock_data:
#             print("No items in stock.")
#         else:
#             for item, qty in sorted(self.stock_data.items()):
#                 print(f"{item} -> {qty}")

#     def check_low_items(self, threshold: int = 5) -> List[str]:
#         """Return list of items below threshold."""
#         if not isinstance(threshold, int) or threshold < 0:
#             threshold = 5
#         return [item for item, qty in self.stock_data.items() if qty < threshold]


# def main():
#     inv = InventorySystem()

#     inv.add_item("apple", 10)
#     inv.add_item("banana", -2)  # Invalid → logged
#     inv.add_item(123, 10)       # Invalid → logged
#     inv.add_item("apple", "ten")  # Invalid → logged
#     inv.remove_item("apple", 3)
#     inv.remove_item("orange", 1)  # Not in stock → logged

#     print(f"\nApple stock: {inv.get_qty('apple')}")
#     print(f"Low items: {inv.check_low_items()}")

#     inv.save_data()
#     inv.print_data()


# if __name__ == "__main__":
#     main()

import json
from datetime import datetime
from typing import Dict, List
import os  # Import os for potential file removal (cleanup)


class InventorySystem:
    """
    Simple inventory manager with validation, logging, and file I/O.
    """

    def __init__(self, file: str = "inventory.json"):
        self.file = file
        self.stock_data: Dict[str, int] = {}
        self.logs: List[str] = []
        self.load_data()

    # --------------------------------------------------------------------- add
    def add_item(self, item: str, qty: int) -> None:
        """Add quantity to an item. Validates input types and quantity."""
        if not isinstance(item, str) or not item.strip():
            self._log("Error: Item must be a non-empty string")
            return
        if not isinstance(qty, int) or qty <= 0:
            self._log(f"Error: Quantity must be a positive integer, got {qty}")
            return

        item = item.strip()
        self.stock_data[item] = self.stock_data.get(item, 0) + qty
        self._log(f"Added {qty} of {item}")

    # ------------------------------------------------------------------ remove
    def remove_item(self, item: str, qty: int) -> None:
        """Remove quantity from an item."""
        if not isinstance(item, str) or not item.strip():
            self._log("Error: Item must be a non-empty string")
            return
        if not isinstance(qty, int) or qty <= 0:
            self._log(f"Error: Quantity must be positive, got {qty}")
            return

        item = item.strip()
        if item not in self.stock_data:
            self._log(f"Error: Cannot remove {qty} of {item} - not in stock")
            return

        # Check for sufficient stock before removing
        if self.stock_data[item] < qty:
            self._log(
                f"Warning: Only {self.stock_data[item]} of {item} in stock. "
                f"Removal aborted."
            )
            return

        self.stock_data[item] -= qty
        if self.stock_data[item] == 0:
            del self.stock_data[item]
        self._log(f"Removed {qty} of {item}")

    # --------------------------------------------------------------------- get
    def get_qty(self, item: str) -> int:
        """Return quantity of an item."""
        if not isinstance(item, str):
            return 0
        return self.stock_data.get(item.strip(), 0)

    # --------------------------------------------------------------------- log
    def _log(self, message: str) -> None:
        """Internal logging with timestamp."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp}: {message}"
        self.logs.append(log_entry)
        print(log_entry)

    # ------------------------------------------------------------------- save
    def save_data(self) -> None:
        """Save inventory to JSON file with error handling."""
        try:
            with open(self.file, "w", encoding="utf-8") as f:
                json.dump(self.stock_data, f, indent=2)
            self._log(f"Data saved to {self.file}")
        except IOError as e:
            # Handle file writing errors
            self._log(f"Failed to save data: {e}")

    # ------------------------------------------------------------------- load
    def load_data(self) -> None:
        """Load inventory from JSON file."""
        try:
            with open(self.file, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    # Ensure loaded data is in the correct format
                    self.stock_data = {
                        str(k): int(v)
                        for k, v in data.items()
                        if isinstance(v, int)
                    }
                self._log(f"Data loaded from {self.file}")
        except FileNotFoundError:
            self._log(f"No existing file {self.file}, starting fresh")
        except json.JSONDecodeError:
            self._log(f"Corrupted JSON in {self.file}, starting fresh")
        except IOError as e:
            # Handle general file reading errors
            self._log(f"Error opening or reading data: {e}")

    # ------------------------------------------------------------------ print
    def print_data(self) -> None:
        """Print current inventory."""
        print("\nItems Report")
        print("-" * 30)
        if not self.stock_data:
            print("No items in stock.")
        else:
            for item, qty in sorted(self.stock_data.items()):
                print(f"{item} -> {qty}")

    # --------------------------------------------------------------- low items
    def check_low_items(self, threshold: int = 5) -> List[str]:
        """Return list of items below threshold."""
        if not isinstance(threshold, int) or threshold < 0:
            threshold = 5
        return [
            item
            for item, qty in self.stock_data.items()
            if qty < threshold
        ]

    # ----------------------------------------------------------- cleanup
    def cleanup(self) -> None:
        """Remove the inventory file."""
        if os.path.exists(self.file):
            os.remove(self.file)
            self._log(f"Cleaned up inventory file: {self.file}")
        else:
            self._log(f"Inventory file not found for cleanup: {self.file}")


# ------------------------------------------------------------------------ main
def main() -> None:
    """Main execution function to demonstrate InventorySystem."""
    inv = InventorySystem()

    inv.add_item("apple", 10)
    inv.add_item("banana", -2)          # Invalid -> logged
    inv.add_item(123, 10)               # Invalid -> logged
    inv.add_item("apple", "ten")        # Invalid -> logged
    inv.add_item("grape", 4)
    inv.remove_item("apple", 3)
    inv.remove_item("orange", 1)        # Not in stock -> logged

    print(f"\nApple stock: {inv.get_qty('apple')}")
    print(f"Low items: {inv.check_low_items()}")

    inv.save_data()
    inv.print_data()

    # inv.cleanup() # Uncomment this line to remove the inventory.json file

if __name__ == "__main__":
    main()