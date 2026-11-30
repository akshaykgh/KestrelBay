-- Vendors, read from data/vendors.csv. Run from the repository root:
--   sqlite3 kestrel.db ".read sql/vendors.sql"
-- lead_time_days is a number of days. A week is 7 days.
-- BXE is 11 weeks, 77 days. The sheet says 56.
-- AFS is 6 weeks, 42 days. The sheet is blank.
-- MNP is 2 weeks, 14 days, which matches the sheet.
-- ASP stays 28 days. Dana gave no Alaska number.
-- DLC is 3 weeks, 21 days. The sheet says "2-3 wks".
-- BBD stays 1 day. That vendor is out, with the fresh items.
-- OCN stays 45 days. Dana gave no number, so the sheet stands.
-- HCS is Harbor Cold Storage, not a seafood supplier, and the sheet
-- has no lead time, so lead_time_days stays blank.
-- Extra weeks of stock are not stored.
-- Blank email and phone stay blank. No rows are added.

DROP TABLE IF EXISTS vendors_csv;
DROP TABLE IF EXISTS vendors;

CREATE TEMP TABLE vendors_csv (
    vendor_code TEXT,
    vendor_name TEXT,
    country TEXT,
    lead_time_days TEXT,
    payment_terms TEXT,
    currency TEXT,
    contact_email TEXT,
    phone TEXT,
    address TEXT
);

.import --csv --skip 1 data/vendors.csv vendors_csv

CREATE TABLE vendors (
    vendor_code TEXT PRIMARY KEY,
    vendor_name TEXT NOT NULL,
    country TEXT NOT NULL,
    lead_time_days INTEGER,
    payment_terms TEXT NOT NULL,
    currency TEXT NOT NULL,
    contact_email TEXT,
    phone TEXT,
    address TEXT NOT NULL
);

INSERT INTO vendors (
    vendor_code,
    vendor_name,
    country,
    lead_time_days,
    payment_terms,
    currency,
    contact_email,
    phone,
    address
)
SELECT
    vendor_code,
    vendor_name,
    country,
    CASE vendor_code
        WHEN 'BXE' THEN 11 * 7
        WHEN 'AFS' THEN 6 * 7
        WHEN 'MNP' THEN 2 * 7
        WHEN 'ASP' THEN 28
        WHEN 'DLC' THEN 3 * 7
        WHEN 'BBD' THEN 1
        WHEN 'OCN' THEN CAST(lead_time_days AS INTEGER)
        ELSE NULL
    END,
    payment_terms,
    currency,
    contact_email,
    phone,
    address
FROM vendors_csv;

DROP TABLE vendors_csv;
