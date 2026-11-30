-- Selling prices, read from data/price_list.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/price_list.sql"
-- Every row in the file is loaded, including the fuel surcharge lines
-- FUEL-SURCH and FUEL SURCHARGE. Those codes are not on the item master.
-- The key is item_code, price_tier, and effective_from.
-- Prices stay as written. Cases stay CS, pounds stay LB, and each stays EA.
-- A blank effective_to stays blank. No rows are added.

DROP TABLE IF EXISTS price_list_csv;
DROP TABLE IF EXISTS price_list;

CREATE TEMP TABLE price_list_csv (
    item_code TEXT,
    price_tier TEXT,
    price TEXT,
    uom TEXT,
    effective_from TEXT,
    effective_to TEXT
);

.import --csv --skip 1 data/price_list.csv price_list_csv

CREATE TABLE price_list (
    item_code TEXT NOT NULL,
    price_tier TEXT NOT NULL,
    price TEXT NOT NULL,
    uom TEXT NOT NULL,
    effective_from TEXT NOT NULL,
    effective_to TEXT,
    PRIMARY KEY (item_code, price_tier, effective_from)
);

INSERT INTO price_list (
    item_code,
    price_tier,
    price,
    uom,
    effective_from,
    effective_to
)
SELECT
    item_code,
    price_tier,
    price,
    uom,
    effective_from,
    effective_to
FROM price_list_csv;

DROP TABLE price_list_csv;
