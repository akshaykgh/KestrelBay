-- Restaurants, groceries, and the cruise line that buy from Kestrel Bay.
-- Rows are read from data/customers.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/customers.sql"
-- INT01 TRANSFER - PVD is the warehouse record for stock moved from
-- New Bedford to Providence, so it is not loaded.
-- Dates stay as they are in the file, including dates from 2009.
-- Blank cells are not filled in, and no rows are added.

DROP TABLE IF EXISTS customers_csv;
DROP TABLE IF EXISTS customers;

CREATE TEMP TABLE customers_csv (
    customer_code TEXT,
    customer_name TEXT,
    customer_type TEXT,
    salesperson TEXT,
    city TEXT,
    state TEXT,
    credit_limit TEXT,
    payment_terms TEXT,
    delivery_route TEXT,
    tax_id TEXT,
    created_date TEXT
);

.import --csv --skip 1 data/customers.csv customers_csv

CREATE TABLE customers (
    customer_code TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    customer_type TEXT NOT NULL,
    salesperson TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT NOT NULL,
    credit_limit INTEGER NOT NULL,
    payment_terms TEXT NOT NULL,
    delivery_route TEXT NOT NULL,
    tax_id TEXT NOT NULL,
    created_date TEXT NOT NULL
);

INSERT INTO customers (
    customer_code,
    customer_name,
    customer_type,
    salesperson,
    city,
    state,
    credit_limit,
    payment_terms,
    delivery_route,
    tax_id,
    created_date
)
SELECT
    customer_code,
    customer_name,
    customer_type,
    salesperson,
    city,
    state,
    credit_limit,
    payment_terms,
    delivery_route,
    tax_id,
    created_date
FROM customers_csv
WHERE customer_type IN ('RESTAURANT', 'GROCERY', 'CRUISE')
  AND customer_code <> 'INT01'
  AND customer_name <> 'TRANSFER - PVD';

DROP TABLE customers_csv;
