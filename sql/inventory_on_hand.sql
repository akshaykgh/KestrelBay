-- On-hand lots for the 15 Nov 2026 night. Today is 16 Nov 2026.
-- Rows are read from data/inventory_on_hand.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/inventory_on_hand.sql"
-- The 14 Nov rows are the same stock from the night before, so they are not loaded.
-- NB, PVD, and HCS stay. A quantity of zero stays. The three ADJ rows stay,
-- including the negative quantity and the blank dates.
-- Item codes starting with FR- or ZZ- are left out.
-- Cases stay CS and pounds stay LB. Blank cells are not filled in.
-- item_code references items(item_code).

DROP TABLE IF EXISTS inventory_on_hand_csv;
DROP TABLE IF EXISTS inventory_on_hand;

CREATE TEMP TABLE inventory_on_hand_csv (
    snapshot_date TEXT,
    item_code TEXT,
    description TEXT,
    location TEXT,
    lot_no TEXT,
    qty TEXT,
    uom TEXT,
    pack_date TEXT,
    expiry_date TEXT,
    received_date TEXT,
    unit_cost TEXT,
    vendor_lot_ref TEXT
);

.import --csv --skip 1 data/inventory_on_hand.csv inventory_on_hand_csv

CREATE TABLE inventory_on_hand (
    snapshot_date TEXT NOT NULL,
    item_code TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT NOT NULL,
    lot_no TEXT NOT NULL,
    qty TEXT NOT NULL,
    uom TEXT NOT NULL,
    pack_date TEXT,
    expiry_date TEXT,
    received_date TEXT,
    unit_cost TEXT,
    vendor_lot_ref TEXT,
    PRIMARY KEY (item_code, location, lot_no),
    FOREIGN KEY (item_code) REFERENCES items (item_code)
);

INSERT INTO inventory_on_hand (
    snapshot_date,
    item_code,
    description,
    location,
    lot_no,
    qty,
    uom,
    pack_date,
    expiry_date,
    received_date,
    unit_cost,
    vendor_lot_ref
)
SELECT
    snapshot_date,
    item_code,
    description,
    location,
    lot_no,
    qty,
    uom,
    pack_date,
    expiry_date,
    received_date,
    unit_cost,
    vendor_lot_ref
FROM inventory_on_hand_csv
WHERE snapshot_date = '2026-11-15'
  AND location IN ('NB', 'PVD', 'HCS')
  AND item_code NOT GLOB 'FR-*'
  AND item_code NOT GLOB 'ZZ-*';

DROP TABLE inventory_on_hand_csv;
