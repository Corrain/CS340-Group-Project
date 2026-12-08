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
    print(f"\nItemIngredients number of entries {label}: ({len(rows)} rows)")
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

    

    try:
        print("CS 340 Group 37 - Coffee Shop Database Tests")

        dao.reset_database()
        print("Database restored to initial state")

        test_read_all_tables(dao)        

        # The sample has no Latte + Chocolate Syrup relationship yet
        original = dao.get_all_item_ingredients()
        assert not any(row["itemID"] == 2 and row["ingredientID"] == 3 for row in original), (
            "Latte + Chocolate Syrup already exists. Re-import the test DDL first."
        )

        print("\nChecking the sale and invoice totals")
        check_totals(dao)

        test_intersection_cud(dao, original)
        test_constraint_errors(dao, original)

        # Database enhancement tests added to demonstrate the new methods in coffeeshop_database.py
        print("\nTesting the three ENHANCEMENT methods")
        
        test_search_items(dao)
        test_get_ingredients_for_item(dao)
        test_sales_summary(dao)

        test_reset_all_tables(dao)

    finally:
        dao.close()

    print("\nALL TESTS PASSED: READ, CREATE, UPDATE, DELETE, ENHANCEMENTS and RESET")

def test_read_all_tables(dao):
    print("Testing the eight READ methods")
    show_and_check("Items", dao.get_all_items())
    # print("Items checked")
    show_and_check("Ingredients", dao.get_all_ingredients())
    # print("Ingredients checked")
    show_and_check("Vendors", dao.get_all_vendors())
    # print("Vendors checked")
    show_and_check("Sales", dao.get_all_sales())
    # print("Sales checked")
    show_and_check("Invoices", dao.get_all_invoices())
    # print("Invoices checked")
    show_and_check("SalesItems", dao.get_all_sale_items())
    # print("SalesItems checked")
    show_and_check("ItemIngredients", dao.get_all_item_ingredients())
    # print("ItemIngredients checked")
    show_and_check("InvoiceIngredients", dao.get_all_invoice_ingredients())
    print("\nPASS: All eight READ methods worked")

def test_intersection_cud(dao, original):
    print("\nTesting CREATE, UPDATE, DELETE on ItemIngredients")
    new_id = None
    try:
        new_id = dao.add_item_ingredient(2, 3, Decimal("0.03"))
        rows = [r for r in dao.get_all_item_ingredients() if r["itemIngredientID"] == new_id]
        assert len(rows) == 1 and (rows[0]["itemID"], rows[0]["ingredientID"]) == (2, 3)
        print("New item ingredient row:", rows[0])
        check_number_of_rows(dao, "after CREATE")
        print("PASS CREATE: new itemIngredientID =", new_id)

        count = dao.update_item_ingredient(new_id, Decimal("0.05"))
        rows = [r for r in dao.get_all_item_ingredients() if r["itemIngredientID"] == new_id]
        assert count == 1 and rows[0]["quantityRequired"] == Decimal("0.05")
        print("Updated item ingredient row:", rows[0])
        check_number_of_rows(dao, "after UPDATE")
        print("PASS UPDATE: quantityRequired =", rows[0]["quantityRequired"])

        count = dao.delete_item_ingredient(new_id)
        assert count == 1
        new_id = None
        check_number_of_rows(dao, "after DELETE")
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

def test_constraint_errors(dao, original):
    print("\nTesting that the constraints reject bad data")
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
    print("PASS: Rejected calls left ItemIngredients unchanged")

def test_search_items(dao):
    print("\nENHANCEMENT 1: Searching for items by name")
    rows = dao.search_items_by_name("Latte")
    name = [row["itemName"] for row in rows]
    assert name == ["Latte"], f"Expected ['Latte'], got {name}"

    rows = dao.search_items_by_name("latte")
    name = [row["itemName"] for row in rows]
    assert name == ["Latte"], f"Expected ['Latte'], got {name}"

    rows = dao.search_items_by_name("LATTE")
    name = [row["itemName"] for row in rows]
    assert name == ["Latte"], f"Expected ['Latte'], got {name}"

    # Check the returned fields, not just the names
    latte = dao.search_items_by_name("Latte")[0]
    assert latte["itemID"] == 2 and latte["unitPrice"] == Decimal("4.50")
    print("Search result row:", latte)

    # Parameterized call: injection-style text is treated as plain text
    assert dao.search_items_by_name("'; DROP TABLE Items; --") == []
    print("PASS: SQL-injection-style text returned nothing and Items is intact")
    print("PASS: search_items_by_name() method works")

def test_get_ingredients_for_item(dao):
    print("\nENHANCEMENT 2: Ingredients and Quantities for an Item")

    expected_recipes = {
        "Espresso": [("Espresso Beans", "kg", Decimal("0.02"))],
        "Latte": [("Espresso Beans", "kg", Decimal("0.02")),
                  ("Whole Milk", "L", Decimal("0.24"))],
        "Hot Chocolate": [("Chocolate Syrup", "L", Decimal("0.03")),
                          ("Whole Milk", "L", Decimal("0.25"))],
    }

    all_item_rows = dao.get_all_item_ingredients()

    for item_name, expected in expected_recipes.items():
        rows = dao.get_ingredients_for_item(item_name)
        print("\nIngredients for " + item_name + ":")
        for row in rows:
            print(row)
        actual = [(r["ingredientName"], r["unit"], r["quantityRequired"]) for r in rows]
        assert actual == expected, f"Expected {expected} for {item_name}, got {actual}"

        # Cross-check against the specific ingredient in the ItemIngredients table
        specific_ingredient = sorted((r["ingredientName"], r["unit"], r["quantityRequired"])
                     for r in all_item_rows if r["itemName"] == item_name)
        assert specific_ingredient == actual, f"{item_name} does not match the ItemIngredients table"
        print("PASS: ingredients for", item_name, "match the expected recipe")

    assert len(dao.get_ingredients_for_item("Latte")) == 2
    assert len(dao.get_ingredients_for_item("Mocha")) == 0
    assert len(dao.get_ingredients_for_item("Chai")) == 0
    print("PASS: items that are not on the menu return no ingredients")

    print("PASS: get_ingredients_for_item() method works")

def test_sales_summary(dao):
    print("\nENHANCEMENT 3: Sales Summary per Item")

    expected_summary = [
        ("Espresso", 2, Decimal("6.00")),
        ("Hot Chocolate", 1, Decimal("4.00")),
        ("Latte", 3, Decimal("13.50")),
    ]
    rows = dao.get_sales_summary()
    for row in rows:
        print(row)
    actual = [(r["itemName"], r["totalQuantitySold"], r["totalRevenue"]) for r in rows]
    assert actual == expected_summary, f"Expected {expected_summary}, got {actual}"
    print("PASS: summary matches the expected quantities and revenue")

    print("PASS: get_sales_summary() method works")

def test_reset_all_tables(dao):
    print("\nDemonstrating database reset on all eight tables")

    # The eight READ methods, so the whole database can be copied before and after
    read_methods = [
        ("Items", dao.get_all_items),
        ("Ingredients", dao.get_all_ingredients),
        ("Vendors", dao.get_all_vendors),
        ("Sales", dao.get_all_sales),
        ("Invoices", dao.get_all_invoices),
        ("SalesItems", dao.get_all_sale_items),
        ("ItemIngredients", dao.get_all_item_ingredients),
        ("InvoiceIngredients", dao.get_all_invoice_ingredients),
    ]

    try:
        dao.reset_database()
        original = {name: read() for name, read in read_methods}
        assert [len(rows) for rows in original.values()] == [3, 3, 3, 3, 4, 5, 5, 5]
        check_number_of_rows(dao, "BEFORE changing the data")

        # Change data in all eight tables. The application class only modifies
        # ItemIngredients, so the other tables are changed with direct SQL (test only)
        cursor = dao.cursor
        cursor.execute("INSERT INTO Items (itemName, description, unitPrice, isActive) "
                       "VALUES ('Mocha', 'Temporary test item', 5.00, 1)")
        cursor.execute("UPDATE Ingredients SET inventoryQty = inventoryQty + 5 WHERE ingredientID = 1")
        cursor.execute("UPDATE Vendors SET phone = '541-555-9999' WHERE vendorID = 1")
        # Deleting a sale also removes its SalesItems rows (ON DELETE CASCADE)
        cursor.execute("DELETE FROM Sales WHERE saleID = 3")
        cursor.execute("UPDATE Invoices SET totalCost = totalCost + 1 WHERE invoiceID = 1")
        cursor.execute("UPDATE InvoiceIngredients SET unitCost = unitCost + 1 WHERE invoiceIngredientID = 1")
        dao.connection.commit()
        # Two extra recipe rows through the application class
        dao.add_item_ingredient(2, 3, Decimal("0.03"))
        dao.add_item_ingredient(1, 3, Decimal("0.03"))

        changed = {name: read() for name, read in read_methods}
        for name, read in read_methods:
            assert changed[name] != original[name], f"{name} was not changed, so RESET cannot be tested on it"
        print("PASS: all eight tables were changed before RESET")
        check_number_of_rows(dao, "BEFORE RESET")

        dao.reset_database()
        restored = {name: read() for name, read in read_methods}
        check_number_of_rows(dao, "AFTER RESET")

        for name, read in read_methods:
            same = restored[name] == original[name]
            assert same, f"RESET did not restore {name}"
        print("PASS: RESET restored all eight tables to the original sample data")

        # Auto-increment counters are restored too: the next new row gets ID 6
        new_id = dao.add_item_ingredient(2, 3, Decimal("0.03"))
        assert new_id == 6, f"Expected the next itemIngredientID to be 6, got {new_id}"
        dao.delete_item_ingredient(new_id)
        print("PASS: ID numbering restarted after RESET (next new ItemIngredients ID was 6)")

        # Running RESET again changes nothing
        dao.reset_database()
        assert {name: read() for name, read in read_methods} == original
        print("PASS: running RESET a second time leaves the data unchanged")
    finally:
        # Always leave the database in its original state, even if a check failed
        dao.reset_database()


if __name__ == "__main__":
    main()
