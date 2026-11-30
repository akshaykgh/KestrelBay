-- Item master, read from data/items.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/items.sql"
-- item_code is the primary key.
-- FR- pack_size is stored empty. ZZ- rows stay, with their blank pack_size.
-- shr-1620 with a trailing space, COD-LOIN with a trailing space, and Sal-Por6
-- are the same products as SHR-1620, COD-LOIN, and SAL-POR6, so they are not loaded.
-- inventory_on_hand.item_code references items(item_code). The on-hand lot
-- still coded shr-1620 with a trailing space is stored as SHR-1620.

PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS items_csv;
DROP TABLE IF EXISTS items;

CREATE TEMP TABLE items_csv (
    item_code TEXT,
    description TEXT,
    category TEXT,
    storage TEXT,
    pack_size TEXT,
    sell_uom TEXT,
    vendor_code TEXT,
    shelf_life_months TEXT,
    status TEXT,
    upc TEXT,
    default_bin TEXT,
    created_date TEXT
);

.import --csv --skip 1 data/items.csv items_csv

CREATE TABLE items (
    item_code TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    storage TEXT NOT NULL,
    pack_size TEXT,
    sell_uom TEXT NOT NULL,
    vendor_code TEXT NOT NULL,
    shelf_life_months TEXT,
    status TEXT,
    upc TEXT,
    default_bin TEXT,
    created_date TEXT NOT NULL
);

INSERT INTO items (
    item_code,
    description,
    category,
    storage,
    pack_size,
    sell_uom,
    vendor_code,
    shelf_life_months,
    status,
    upc,
    default_bin,
    created_date
)
SELECT
    item_code,
    description,
    category,
    storage,
    CASE WHEN item_code GLOB 'FR-*' THEN '' ELSE pack_size END,
    sell_uom,
    vendor_code,
    shelf_life_months,
    status,
    upc,
    default_bin,
    created_date
FROM items_csv
WHERE item_code NOT IN ('shr-1620 ', 'COD-LOIN ', 'Sal-Por6');

DROP TABLE items_csv;

CREATE TABLE inventory_on_hand_ref (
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

INSERT INTO inventory_on_hand_ref (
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
    CASE WHEN item_code = 'shr-1620 ' THEN 'SHR-1620' ELSE item_code END,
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
FROM inventory_on_hand;

DROP TABLE inventory_on_hand;
ALTER TABLE inventory_on_hand_ref RENAME TO inventory_on_hand;

PRAGMA foreign_keys = ON;
