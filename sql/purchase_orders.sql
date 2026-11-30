-- Purchase order lines, read from data/purchase_orders.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/purchase_orders.sql"
-- Received, closed, and cancelled lines stay. Dana filters those later.
-- PO-260439 line 1 and PO-260445 line 1 are pasted twice, exactly the same,
-- so one of each is kept. The table has 375 rows.
-- The key is po_no and line_no. A PO number on its own is not unique.
-- vendor_code references vendors(vendor_code). item_code references items(item_code).
-- COD-LOIN with a trailing space on PO-260168 and PO-260326 is stored as COD-LOIN.
-- shr-1620 with a trailing space on PO-260182 is stored as SHR-1620.
-- Sal-Por6 on PO-260409 and PO-260423 is stored as SAL-POR6.
-- container_no stays blank where the file leaves it blank. buyer is a name.
-- Dates, quantities, and status stay as they are.
-- No rows are added, and blanks are not filled in.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS purchase_orders_csv;
DROP TABLE IF EXISTS purchase_orders;

CREATE TEMP TABLE purchase_orders_csv (
    po_no TEXT,
    line_no TEXT,
    vendor_code TEXT,
    item_code TEXT,
    order_date TEXT,
    expected_date TEXT,
    qty_ordered TEXT,
    qty_received TEXT,
    uom TEXT,
    unit_cost TEXT,
    status TEXT,
    incoterms TEXT,
    container_no TEXT,
    buyer TEXT
);

.import --csv --skip 1 data/purchase_orders.csv purchase_orders_csv

CREATE TABLE purchase_orders (
    po_no TEXT NOT NULL,
    line_no TEXT NOT NULL,
    vendor_code TEXT NOT NULL,
    item_code TEXT NOT NULL,
    order_date TEXT NOT NULL,
    expected_date TEXT NOT NULL,
    qty_ordered TEXT NOT NULL,
    qty_received TEXT NOT NULL,
    uom TEXT NOT NULL,
    unit_cost TEXT NOT NULL,
    status TEXT NOT NULL,
    incoterms TEXT NOT NULL,
    container_no TEXT,
    buyer TEXT NOT NULL,
    PRIMARY KEY (po_no, line_no),
    FOREIGN KEY (vendor_code) REFERENCES vendors (vendor_code),
    FOREIGN KEY (item_code) REFERENCES items (item_code)
);

INSERT INTO purchase_orders (
    po_no,
    line_no,
    vendor_code,
    item_code,
    order_date,
    expected_date,
    qty_ordered,
    qty_received,
    uom,
    unit_cost,
    status,
    incoterms,
    container_no,
    buyer
)
SELECT DISTINCT
    po_no,
    line_no,
    vendor_code,
    CASE
        WHEN po_no IN ('PO-260168', 'PO-260326') AND item_code = 'COD-LOIN ' THEN 'COD-LOIN'
        WHEN po_no = 'PO-260182' AND item_code = 'shr-1620 ' THEN 'SHR-1620'
        WHEN po_no IN ('PO-260409', 'PO-260423') AND item_code = 'Sal-Por6' THEN 'SAL-POR6'
        ELSE item_code
    END,
    order_date,
    expected_date,
    qty_ordered,
    qty_received,
    uom,
    unit_cost,
    status,
    incoterms,
    container_no,
    buyer
FROM purchase_orders_csv;

DROP TABLE purchase_orders_csv;
