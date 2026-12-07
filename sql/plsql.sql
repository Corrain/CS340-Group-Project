-- CS 340 Project Final - Group 37 

-- PL/SQL Procedures for Coffee Shop Inventory and Sales Management System
-- Team members: Carl Curran and Thien Ngan Nguyen

-- Each read procedure returns all records from one of the eight project tables
-- Python passes user values safely with %s placeholders

-- This code is our own work.


-- Reset the database to the initial state with sample data
-- This procedure resets all tables and contents as defined in the DDL.sql file, including sample data. It is useful for testing and development purposes.
DROP PROCEDURE IF EXISTS sp_ResetDB;
DELIMITER //
CREATE PROCEDURE sp_ResetDB()
BEGIN
    -- Drop all tables if they exist
    SET FOREIGN_KEY_CHECKS = 0;
    DROP TABLE IF EXISTS InvoiceIngredients;
    DROP TABLE IF EXISTS ItemIngredients;
    DROP TABLE IF EXISTS SalesItems;
    DROP TABLE IF EXISTS Invoices;
    DROP TABLE IF EXISTS Sales;
    DROP TABLE IF EXISTS Vendors;
    DROP TABLE IF EXISTS Ingredients;
    DROP TABLE IF EXISTS Items;
    SET FOREIGN_KEY_CHECKS = 1;

    -- Recreate tables and insert sample data
    -- The SQL statements below should match those in the DDL.sql file, including sample data insertion.
    
    -- Create tables and insert sample data here...
    -- Main tables 

    -- The Items table contains the menu items sold by the coffee shop.
    CREATE TABLE Items ( 
        itemID INT NOT NULL AUTO_INCREMENT, 
        itemName VARCHAR(100) NOT NULL UNIQUE, 
        description VARCHAR(255) NULL, 
        unitPrice DECIMAL(8,2) NOT NULL, 
        isActive BOOLEAN NOT NULL, 
        PRIMARY KEY (itemID) 
    ) ENGINE=InnoDB; 

    -- The Ingredients table contains the ingredients used to make the menu items.
    CREATE TABLE Ingredients ( 
        ingredientID INT NOT NULL AUTO_INCREMENT, 
        ingredientName VARCHAR(100) NOT NULL UNIQUE, 
        description VARCHAR(255) NULL, 
        unit VARCHAR(20) NOT NULL, 
        inventoryQty DECIMAL(10,2) NOT NULL, 
        reorderLevel DECIMAL(10,2) NOT NULL, 
        shelfLifeDays INT NULL, 
        PRIMARY KEY (ingredientID) 
    ) ENGINE=InnoDB; 

    -- The Vendors table contains the vendors that supply the ingredients.
    CREATE TABLE Vendors ( 
        vendorID INT NOT NULL AUTO_INCREMENT, 
        vendorName VARCHAR(100) NOT NULL UNIQUE, 
        address VARCHAR(255) NULL, 
        phone VARCHAR(20) NULL, 
        contactEmail VARCHAR(100) NULL, 
        PRIMARY KEY (vendorID) 
    ) ENGINE=InnoDB; 

    -- The Sales table contains the sales transactions.
    CREATE TABLE Sales ( 
        saleID INT NOT NULL AUTO_INCREMENT, 
        saleDateTime DATETIME NOT NULL, 
        totalSaleValue DECIMAL(10,2) NOT NULL, 
        PRIMARY KEY (saleID) 
    ) ENGINE=InnoDB; 

    -- The Invoices table contains the invoices received from vendors for ingredients purchased.
    CREATE TABLE Invoices ( 
        invoiceID INT NOT NULL AUTO_INCREMENT, 
        vendorID INT NOT NULL, 
        invoiceDate DATE NOT NULL, 
        totalCost DECIMAL(10,2) NOT NULL, 
        PRIMARY KEY (invoiceID), 
        FOREIGN KEY (vendorID) REFERENCES Vendors(vendorID) 
            ON DELETE RESTRICT ON UPDATE CASCADE 
    ) ENGINE=InnoDB; 

    -- Each intersection table has its own primary key and two foreign keys. 
    -- A UNIQUE pair prevents the same relationship from being entered twice. 

    -- The SalesItems table contains the items sold in each sale transaction.
    CREATE TABLE SalesItems ( 
        saleItemID INT NOT NULL AUTO_INCREMENT, 
        saleID INT NOT NULL, 
        itemID INT NOT NULL, 
        quantity INT NOT NULL, 
        salePrice DECIMAL(8,2) NOT NULL, 
        PRIMARY KEY (saleItemID), 
        UNIQUE (saleID, itemID), 
        FOREIGN KEY (saleID) REFERENCES Sales(saleID) 
            ON DELETE CASCADE ON UPDATE CASCADE, 
        FOREIGN KEY (itemID) REFERENCES Items(itemID) 
            ON DELETE RESTRICT ON UPDATE CASCADE 
    ) ENGINE=InnoDB; 

    -- The ItemIngredients table contains the ingredients required to make each menu item.
    CREATE TABLE ItemIngredients ( 
        itemIngredientID INT NOT NULL AUTO_INCREMENT, 
        itemID INT NOT NULL, 
        ingredientID INT NOT NULL, 
        quantityRequired DECIMAL(10,2) NOT NULL, 
        CHECK (quantityRequired > 0), 
        PRIMARY KEY (itemIngredientID), 
        UNIQUE (itemID, ingredientID), 
        FOREIGN KEY (itemID) REFERENCES Items(itemID) 
            ON DELETE CASCADE ON UPDATE CASCADE, 
        FOREIGN KEY (ingredientID) REFERENCES Ingredients(ingredientID) 
            ON DELETE RESTRICT ON UPDATE CASCADE 
    ) ENGINE=InnoDB; 

    -- The InvoiceIngredients table contains the ingredients purchased in each invoice from a vendor.
    CREATE TABLE InvoiceIngredients ( 
        invoiceIngredientID INT NOT NULL AUTO_INCREMENT, 
        invoiceID INT NOT NULL, 
        ingredientID INT NOT NULL, 
        quantityPurchased DECIMAL(10,2) NOT NULL, 
        unitCost DECIMAL(10,2) NOT NULL, 
        PRIMARY KEY (invoiceIngredientID), 
        UNIQUE (invoiceID, ingredientID), 
        FOREIGN KEY (invoiceID) REFERENCES Invoices(invoiceID) 
            ON DELETE CASCADE ON UPDATE CASCADE, 
        FOREIGN KEY (ingredientID) REFERENCES Ingredients(ingredientID) 
            ON DELETE RESTRICT ON UPDATE CASCADE 
    ) ENGINE=InnoDB; 

    -- Sample data below matches the PDF tables. 
    START TRANSACTION; 
    INSERT INTO Items (itemID, itemName, description, unitPrice, isActive) VALUES 
        (1, 'Espresso', 'Double espresso', 3.00, 1), 
        (2, 'Latte', 'Espresso with steamed milk', 4.50, 1), 
        (3, 'Hot Chocolate', NULL, 4.00, 1); 

    INSERT INTO Ingredients (ingredientID, ingredientName, description, unit, inventoryQty, reorderLevel, shelfLifeDays) VALUES 
        (1, 'Espresso Beans', NULL, 'kg', 4.50, 1.00, 90), 
        (2, 'Whole Milk', 'Refrigerated dairy milk', 'L', 12.00, 4.00, 7), 
        (3, 'Chocolate Syrup', NULL, 'L', 2.00, 0.50, 180); 

    INSERT INTO Vendors (vendorID, vendorName, address, phone, contactEmail) VALUES 
        (1, 'Cascadia Cafe Supply', '100 Market Way, Corvallis, OR', '541-555-0131', 'orders@cascadia.example.com'), 
        (2, 'Cocoa Pantry Wholesale', '250 Depot Rd, Albany, OR', '541-555-0132', 'orders@cocoa.example.com'), 
        (3, 'Willamette Dairy Co.', NULL, '541-555-0133', 'orders@dairy.example.com'); 

    INSERT INTO Sales (saleID, saleDateTime, totalSaleValue) VALUES 
        (1, '2026-10-23 09:15:00', 12.00), 
        (2, '2026-10-23 10:05:00', 4.50), 
        (3, '2026-10-24 11:30:00', 7.00); 

    -- Get the vendor ID by name instead of hard-coding the foreign key. 
    INSERT INTO Invoices (invoiceID, vendorID, invoiceDate, totalCost) VALUES 
        (1, (SELECT vendorID FROM Vendors WHERE vendorName = 'Cascadia Cafe Supply'), '2026-10-19', 73.00), 
        (2, (SELECT vendorID FROM Vendors WHERE vendorName = 'Cascadia Cafe Supply'), '2026-10-20', 37.50), 
        (3, (SELECT vendorID FROM Vendors WHERE vendorName = 'Cocoa Pantry Wholesale'), '2026-10-21', 30.00), 
        (4, (SELECT vendorID FROM Vendors WHERE vendorName = 'Willamette Dairy Co.'), '2026-10-22', 19.20); 

    -- Look up each sale by its date/time and each item by its name. 
    INSERT INTO SalesItems (saleItemID, saleID, itemID, quantity, salePrice) VALUES 
        (1, (SELECT saleID FROM Sales WHERE saleDateTime = '2026-10-23 09:15:00'), (SELECT itemID FROM Items WHERE itemName = 'Latte'), 2, 4.50), 
        (2, (SELECT saleID FROM Sales WHERE saleDateTime = '2026-10-23 09:15:00'), (SELECT itemID FROM Items WHERE itemName = 'Espresso'), 1, 3.00), 
        (3, (SELECT saleID FROM Sales WHERE saleDateTime = '2026-10-23 10:05:00'), (SELECT itemID FROM Items WHERE itemName = 'Latte'), 1, 4.50), 
        (4, (SELECT saleID FROM Sales WHERE saleDateTime = '2026-10-24 11:30:00'), (SELECT itemID FROM Items WHERE itemName = 'Hot Chocolate'), 1, 4.00), 
        (5, (SELECT saleID FROM Sales WHERE saleDateTime = '2026-10-24 11:30:00'), (SELECT itemID FROM Items WHERE itemName = 'Espresso'), 1, 3.00); 

    -- Get the menu item and ingredient IDs from their names. 
    INSERT INTO ItemIngredients (itemIngredientID, itemID, ingredientID, quantityRequired) VALUES 
        (1, (SELECT itemID FROM Items WHERE itemName = 'Espresso'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Espresso Beans'), 0.02), 
        (2, (SELECT itemID FROM Items WHERE itemName = 'Latte'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Espresso Beans'), 0.02), 
        (3, (SELECT itemID FROM Items WHERE itemName = 'Latte'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Whole Milk'), 0.24), 
        (4, (SELECT itemID FROM Items WHERE itemName = 'Hot Chocolate'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Whole Milk'), 0.25), 
        (5, (SELECT itemID FROM Items WHERE itemName = 'Hot Chocolate'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Chocolate Syrup'), 0.03); 

    -- Match each invoice by its date and each ingredient by its name. 
    -- The four sample invoices have different invoice dates. 
    INSERT INTO InvoiceIngredients (invoiceIngredientID, invoiceID, ingredientID, quantityPurchased, unitCost) VALUES 
        (1, (SELECT invoiceID FROM Invoices WHERE invoiceDate = '2026-10-19'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Espresso Beans'), 2.00, 24.00), 
        (2, (SELECT invoiceID FROM Invoices WHERE invoiceDate = '2026-10-19'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Whole Milk'), 10.00, 2.50), 
        (3, (SELECT invoiceID FROM Invoices WHERE invoiceDate = '2026-10-20'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Espresso Beans'), 1.50, 25.00), 
        (4, (SELECT invoiceID FROM Invoices WHERE invoiceDate = '2026-10-21'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Chocolate Syrup'), 3.00, 10.00), 
        (5, (SELECT invoiceID FROM Invoices WHERE invoiceDate = '2026-10-22'), (SELECT ingredientID FROM Ingredients WHERE ingredientName = 'Whole Milk'), 8.00, 2.40); 
    COMMIT; 


    
END //
DELIMITER ;

-- READ for all eight tables
DROP PROCEDURE IF EXISTS sp_ReadAllItems;
DELIMITER //
CREATE PROCEDURE sp_ReadAllItems()
BEGIN
    SELECT itemID, itemName, description, unitPrice, isActive FROM Items ORDER BY itemID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllIngredients;
DELIMITER //
CREATE PROCEDURE sp_ReadAllIngredients()
BEGIN
    SELECT ingredientID, ingredientName, description, unit, inventoryQty,
        reorderLevel, shelfLifeDays
    FROM Ingredients ORDER BY ingredientID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllVendors;
DELIMITER //
CREATE PROCEDURE sp_ReadAllVendors()
BEGIN
    SELECT vendorID, vendorName, address, phone, contactEmail
    FROM Vendors ORDER BY vendorID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllSales;
DELIMITER //
CREATE PROCEDURE sp_ReadAllSales()
BEGIN
    SELECT saleID, saleDateTime, totalSaleValue FROM Sales ORDER BY saleID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllInvoices;
DELIMITER //
CREATE PROCEDURE sp_ReadAllInvoices()
BEGIN
    SELECT invoiceID, vendorID, invoiceDate, totalCost FROM Invoices ORDER BY invoiceID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllSalesItems;
DELIMITER //
CREATE PROCEDURE sp_ReadAllSalesItems()
BEGIN
    SELECT si.saleItemID, si.saleID, si.itemID, i.itemName, si.quantity, si.salePrice
    FROM SalesItems AS si
    JOIN Items AS i ON si.itemID = i.itemID
    ORDER BY si.saleItemID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllItemIngredients;
DELIMITER //
CREATE PROCEDURE sp_ReadAllItemIngredients()
BEGIN
    SELECT ii.itemIngredientID, ii.itemID, i.itemName, ii.ingredientID,
           ing.ingredientName, ing.unit, ii.quantityRequired
    FROM ItemIngredients AS ii
    JOIN Items AS i ON ii.itemID = i.itemID
    JOIN Ingredients AS ing ON ii.ingredientID = ing.ingredientID
    ORDER BY ii.itemIngredientID;
END //
DELIMITER ;

DROP PROCEDURE IF EXISTS sp_ReadAllInvoiceIngredients;
DELIMITER //
CREATE PROCEDURE sp_ReadAllInvoiceIngredients()
BEGIN
    SELECT ii.invoiceIngredientID, ii.invoiceID, ii.ingredientID,
           ing.ingredientName, ii.quantityPurchased, ii.unitCost
    FROM InvoiceIngredients AS ii
    JOIN Ingredients AS ing ON ii.ingredientID = ing.ingredientID
    ORDER BY ii.invoiceIngredientID;
END //
DELIMITER ;

-- Only ItemIngredients has CREATE, UPDATE and DELETE in this step

-- CREATE one intersection-table row
DROP PROCEDURE IF EXISTS sp_AddItemIngredient;
DELIMITER //
CREATE PROCEDURE sp_AddItemIngredient(
    IN p_itemID INT,
    IN p_ingredientID INT,
    IN p_quantityRequired DECIMAL(10, 2),
    OUT p_id INT
)
BEGIN
    INSERT INTO ItemIngredients (itemID, ingredientID, quantityRequired)
    VALUES (p_itemID, p_ingredientID, p_quantityRequired);
    -- SELECT LAST_INSERT_ID() INTO p_id;
    SET p_id = LAST_INSERT_ID();
END //
DELIMITER ;

-- UPDATE a specific row
DROP PROCEDURE IF EXISTS sp_UpdateItemIngredient;
DELIMITER //
CREATE PROCEDURE sp_UpdateItemIngredient(
    IN p_itemIngredientID INT,
    IN p_quantityRequired DECIMAL(10, 2)
)
BEGIN
    UPDATE ItemIngredients
    SET quantityRequired = p_quantityRequired
    WHERE itemIngredientID = p_itemIngredientID;
END //
DELIMITER ;

-- Delete a specific row
DROP PROCEDURE IF EXISTS sp_DeleteItemIngredient;
DELIMITER //
CREATE PROCEDURE sp_DeleteItemIngredient(
    IN p_itemIngredientID INT
)
BEGIN
    DELETE FROM ItemIngredients WHERE itemIngredientID = p_itemIngredientID;
END //
DELIMITER ;

-- Enhancement Procedures for the Coffee Shop Inventory and Sales Management System

-- 1. Add a SELECT method to search for Items by name.
DROP PROCEDURE IF EXISTS sp_SearchItemsByName;
DELIMITER //
CREATE PROCEDURE sp_SearchItemsByName(
    IN p_itemName VARCHAR(100)
)
BEGIN
    SELECT itemID, itemName, description, unitPrice, isActive
    FROM Items
    WHERE itemName LIKE CONCAT('%', p_itemName, '%')
    ORDER BY itemID;
END //
DELIMITER ;

-- 2. Add a SELECT method to display the Ingredients and quantities required for a selected Item using JOINs.
DROP PROCEDURE IF EXISTS sp_GetIngredientsForItem;
DELIMITER //
CREATE PROCEDURE sp_GetIngredientsForItem(
    IN p_itemName VARCHAR(100)
)
BEGIN
    SELECT ing.ingredientName, ing.unit, ii.quantityRequired
    FROM ItemIngredients AS ii
    JOIN Ingredients AS ing ON ii.ingredientID = ing.ingredientID
    WHERE ii.itemID = (
        SELECT itemID FROM Items WHERE itemName = p_itemName
    )
    ORDER BY ing.ingredientName;
END //
DELIMITER ;

-- 3. Add a sales summary to display the total quantity sold and total revenue for each Item using JOINs, SUM and GROUP BY.
DROP PROCEDURE IF EXISTS sp_GetSalesSummary;
DELIMITER //
CREATE PROCEDURE sp_GetSalesSummary()
BEGIN
    SELECT i.itemName, SUM(si.quantity) AS totalQuantitySold, SUM(si.salePrice * si.quantity) AS totalRevenue
    FROM SalesItems AS si
    JOIN Items AS i ON si.itemID = i.itemID
    GROUP BY i.itemName
    ORDER BY i.itemName;
END //
DELIMITER ;
