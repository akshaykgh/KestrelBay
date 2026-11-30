-- Sales lines, read from data/sales_lines.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/sales_lines.sql"
-- Restaurants, groceries, and the cruise line stay.
-- INT01 TRANSFER - PVD is stock moved from New Bedford to Providence,
-- so those 378 lines are not loaded. They are not sales.
-- Invoiced, open, and cancelled lines stay. A zero price stays.
-- A negative quantity stays. Dana filters samples and credits later.
-- The table has 15,372 rows.
-- The key is order_no and line_no. An order number on its own is not unique.
-- customer_code references customers(customer_code).
-- item_code references items(item_code).
-- COD-LOIN with a trailing space is stored as COD-LOIN.
-- shr-1620 with a trailing space is stored as SHR-1620.
-- Sal-Por6 is stored as SAL-POR6.
-- salesperson, customer_name, and item_description are text, not references.
-- Quantity can be a decimal. Dates, prices, and status stay as they are.
-- No rows are added, and blanks are not filled in.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS sales_lines_csv;
DROP TABLE IF EXISTS sales_lines;

CREATE TEMP TABLE sales_lines_csv (
    order_no TEXT,
    line_no TEXT,
    order_date TEXT,
    ship_date TEXT,
    customer_code TEXT,
    customer_name TEXT,
    item_code TEXT,
    item_description TEXT,
    qty TEXT,
    uom TEXT,
    unit_price TEXT,
    ext_price TEXT,
    status TEXT,
    salesperson TEXT
);

.import --csv --skip 1 data/sales_lines.csv sales_lines_csv

CREATE TABLE sales_lines (
    order_no TEXT NOT NULL,
    line_no TEXT NOT NULL,
    order_date TEXT NOT NULL,
    ship_date TEXT NOT NULL,
    customer_code TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    item_code TEXT NOT NULL,
    item_description TEXT NOT NULL,
    qty REAL NOT NULL,
    uom TEXT NOT NULL,
    unit_price TEXT NOT NULL,
    ext_price TEXT NOT NULL,
    status TEXT NOT NULL,
    salesperson TEXT NOT NULL,
    PRIMARY KEY (order_no, line_no),
    FOREIGN KEY (customer_code) REFERENCES customers (customer_code),
    FOREIGN KEY (item_code) REFERENCES items (item_code)
);

INSERT INTO sales_lines (
    order_no,
    line_no,
    order_date,
    ship_date,
    customer_code,
    customer_name,
    item_code,
    item_description,
    qty,
    uom,
    unit_price,
    ext_price,
    status,
    salesperson
)
SELECT
    order_no,
    line_no,
    order_date,
    ship_date,
    customer_code,
    customer_name,
    CASE
        WHEN item_code = 'COD-LOIN ' THEN 'COD-LOIN'
        WHEN item_code = 'shr-1620 ' THEN 'SHR-1620'
        WHEN item_code = 'Sal-Por6' THEN 'SAL-POR6'
        ELSE item_code
    END,
    item_description,
    qty,
    uom,
    unit_price,
    ext_price,
    status,
    salesperson
FROM sales_lines_csv
WHERE customer_code <> 'INT01'
  AND customer_name <> 'TRANSFER - PVD'
  AND status IN ('INVOICED', 'OPEN', 'CANCELLED');

DROP TABLE sales_lines_csv;
