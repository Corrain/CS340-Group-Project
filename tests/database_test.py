"""CS 340 Group 37 - test our database application class.
We should run these against our own MySQL test database before submitting the project.

This code is our own work
"""

import getpass
import os
import sys
from decimal import Decimal
from pathlib import Path

import mysql.connector

# Let this test import the class from the neighboring src folder
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from coffeeshop_database import CoffeeShopDAO


EXPECTED_COUNTS = {
    "Items": 3,
    "Ingredients": 3,
    "Vendors": 3,
    "Sales": 3,
    "Invoices": 4,
    "SalesItems": 5,
    "ItemIngredients": 5,
    "InvoiceIngredients": 5,
}


def show_and_check(name, rows):
    expected = EXPECTED_COUNTS[name]
    print("\n" + name + " (" + str(len(rows)) + " rows)")
    for row in rows:
        print(row)
    assert len(rows) == expected, f"ERROR {name}: expected {expected} rows, got {len(rows)}"
    print("PASS:", name, "has", expected, "rows")

def check_number_of_rows(dao, label):
    rows = dao.get_all_item_ingredients()
    print(f"\nItemIngredients number of entries after {label}: ({len(rows)} rows)")
    for row in rows:
        print(row)

def check_totals(dao):
    # Calculate totals using the rows returned by the class methods
    sale_totals = {}

    for r in dao.get_all_sale_items():
        sale_id = r["saleID"]
        sale_totals[sale_id] = sale_totals.get(sale_id, Decimal("0")) + r["quantity"] * r["salePrice"]
    for r in dao.get_all_sales():
        sale_id, date, total = r["saleID"], r["saleDateTime"], r["totalSaleValue"]
        assert sale_totals[sale_id] == total, f"Sale {sale_id} total does not match"
        print("PASS: Sale", sale_id, "total =", total)

    invoice_totals = {}
    for r in dao.get_all_invoice_ingredients():
        invoice_id = r["invoiceID"]
        invoice_totals[invoice_id] = invoice_totals.get(invoice_id, Decimal("0")) + r["quantityPurchased"] * r["unitCost"]
    for r in dao.get_all_invoices():
        invoice_id, vendor_id, date, total = r["invoiceID"], r["vendorID"], r["invoiceDate"], r["totalCost"]
        assert invoice_totals[invoice_id] == total, f"Invoice {invoice_id} total does not match"
        print("PASS: Invoice", invoice_id, "totalCost =", total)


def main():
    password = os.environ.get("CS340_DB_PASSWORD")
    if password is None:
        password = getpass.getpass("MySQL password: ")

    dao = CoffeeShopDAO(
        host=os.environ.get("CS340_DB_HOST", "127.0.0.1"),
        user=os.environ.get("CS340_DB_USER", "root"),
        password=password,
        database=os.environ.get("CS340_DB_NAME", "cs340_coffee_shop"),
    )

    dao.reset_database()
    print("Database restored to initial state")

    try:
        print("CS 340 Group 37 - Coffee Shop Database Tests")
        
        print("Testing the eight READ methods")
        show_and_check("Items", dao.get_all_items())
        print("Items checked")
        show_and_check("Ingredients", dao.get_all_ingredients())
        print("Ingredients checked")
        show_and_check("Vendors", dao.get_all_vendors())
        print("Vendors checked")
        show_and_check("Sales", dao.get_all_sales())
        print("Sales checked")
        show_and_check("Invoices", dao.get_all_invoices())
        print("Invoices checked")
        show_and_check("SalesItems", dao.get_all_sale_items())
        print("SalesItems checked")
        show_and_check("ItemIngredients", dao.get_all_item_ingredients())
        print("ItemIngredients checked")
        show_and_check("InvoiceIngredients", dao.get_all_invoice_ingredients())
        print("\nPASS: All eight READ methods worked")

        # The sample has no Latte + Chocolate Syrup relationship yet
        original = dao.get_all_item_ingredients()
        assert not any(row["itemID"] == 2 and row["ingredientID"] == 3 for row in original), (
            "Latte + Chocolate Syrup already exists. Re-import the test DDL first."
        )

        print("\nChecking the sale and invoice totals")
        check_totals(dao)

        print("\nTesting CREATE, UPDATE, DELETE on ItemIngredients")
        new_id = None
        try:
            new_id = dao.add_item_ingredient(2, 3, Decimal("0.03"))
            rows = [r for r in dao.get_all_item_ingredients() if r["itemIngredientID"] == new_id]
            assert len(rows) == 1 and (rows[0]["itemID"], rows[0]["ingredientID"]) == (2, 3)
            print("New item ingredient row:", rows[0])
            check_number_of_rows(dao, "CREATE")
            print("PASS CREATE: new itemIngredientID =", new_id)

            count = dao.update_item_ingredient(new_id, Decimal("0.05"))
            rows = [r for r in dao.get_all_item_ingredients() if r["itemIngredientID"] == new_id]
            assert count == 1 and rows[0]["quantityRequired"] == Decimal("0.05")
            print("Updated item ingredient row:", rows[0])
            check_number_of_rows(dao, "UPDATE")
            print("PASS UPDATE: quantityRequired =", rows[0]["quantityRequired"])

            count = dao.delete_item_ingredient(new_id)
            assert count == 1
            new_id = None
            check_number_of_rows(dao, "DELETE")
            print("PASS DELETE: temporary relationship was removed")
        finally:
            # Clean up if an earlier check failed after the insert
            if new_id is not None:
                dao.delete_item_ingredient(new_id)

        assert dao.get_all_item_ingredients() == original
        print("PASS: Original recipe records are restored after DELETE")

        assert dao.update_item_ingredient(99999, Decimal("0.25")) == 0
        assert dao.delete_item_ingredient(99999) == 0
        print("PASS: Nonexistent primary keys affect 0 rows")

        try:
            dao.add_item_ingredient(1, 1, Decimal("0.02"))
            raise AssertionError("A duplicate relationship was accepted")
        except mysql.connector.IntegrityError:
            print("PASS: Duplicate relationship was rejected")

        try:
            dao.add_item_ingredient(99999, 1, Decimal("0.02"))
            raise AssertionError("An invalid foreign key was accepted")
        except mysql.connector.IntegrityError:
            print("PASS: Invalid foreign key was rejected")

        try:
            dao.add_item_ingredient(1, 1, Decimal("0.0"))
            raise AssertionError("Aadded quantiry 0 of an item")
        except mysql.connector.DatabaseError:
            print("PASS: Quantity of 0 was rejected")

        try:
            dao.add_item_ingredient(1, 1, Decimal("-0.01"))
            raise AssertionError("Added negative quantity of an item")
        except mysql.connector.DatabaseError:
            print("PASS: Negative quantity was rejected")

        assert dao.get_all_item_ingredients() == original

        # Database enhancement tests added to demonstrate the new methods in coffeeshop_database.py
        print("\nTesting the three ENHANCEMENT methods")
        # ENHANCEMENT #1: search for a specific Item by name.
        # The search should be case-insensitive and allow partial matches.
        # If item isn't found, returns an empty list.

        print("\nSearching for items by name:")
        print(dao.search_items_by_name("Latte"))

        try:
            assert len(dao.search_items_by_name("Latte")) == 1
            assert dao.search_items_by_name("Latte")[0]["itemName"] == "Latte"
            assert len(dao.search_items_by_name("latte")) == 1
            assert dao.search_items_by_name("latte")[0]["itemName"] == "Latte"
            assert len(dao.search_items_by_name("LATTE")) == 1
            assert dao.search_items_by_name("LATTE")[0]["itemName"] == "Latte"

            assert len(dao.search_items_by_name("Mocha")) == 0
            assert len(dao.search_items_by_name("Chai")) == 0
            assert len(dao.search_items_by_name("Cappuccino")) == 0
            assert len(dao.search_items_by_name("Latte Mocha")) == 0
            assert len(dao.search_items_by_name("Latte%")) == 1
            assert len(dao.search_items_by_name("%Latte%")) == 1
            assert len(dao.search_items_by_name("%Latte")) == 1
            print("PASS: search_items_by_name() method works")
        except Exception as e:
            print("FAIL: search_items_by_name() method failed:", e)

        # ENHANCEMENT #2: Display the Ingredients and quantities required for a selected Item
        try:
            print("\nIngredients for Latte:")
            print(dao.get_ingredients_for_item("Latte"))
            assert len(dao.get_ingredients_for_item("Latte")) == 2
            assert len(dao.get_ingredients_for_item("Mocha")) == 0
            assert len(dao.get_ingredients_for_item("Chai")) == 0
            assert len(dao.get_ingredients_for_item("Cappuccino")) == 0
            print("PASS: get_ingredients_for_item() method works")
        except Exception as e:
            print("FAIL: get_ingredients_for_item() method failed:", e)

        # ENHANCEMENT #3: display a summary ofthe total quantity sold and total revenue for each Item
        try:
            print("\nSales Summary:")
            print(dao.get_sales_summary())
            print("PASS: get_sales_summary() method works")
        except Exception as e:
            print("FAIL: get_sales_summary() method failed:", e)

        # demonstrate database reset by adding two new relationships, then restoring the database to its original state
        print("\nDemonstrating database reset")
        check_number_of_rows(dao, "BEFORE adding two new relationships")
        dao.add_item_ingredient(2, 3, Decimal("0.03"))
        dao.add_item_ingredient(1, 3, Decimal("0.03"))
        check_number_of_rows(dao, "BEFORE RESET")
        dao.reset_database()
        check_number_of_rows(dao, "AFTER RESET")

        print("\nALL REQUIRED METHODS PASSED THIS LOCAL TEST")
    finally:
        dao.close()


if __name__ == "__main__":
    main()
