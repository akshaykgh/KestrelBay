"""Position and weeks of cover, read from kestrel.db.

Demand window: the 52 weeks ending 15 November 2026.
Ship dates from 2025-11-17 through 2026-11-15, divided by 52.

Position is sellable on hand, minus open sales quantity, plus inbound.
An item needs an order when weeks of cover are shorter than the vendor
lead time. Zero demand is not a run-out. This module does not suggest
a buy quantity. Item detail uses these same rules, one row at a time.
"""

import sqlite3
from datetime import date
from pathlib import Path

DB = Path(__file__).resolve().parent / "kestrel.db"

TODAY = "2026-11-16"
SNAPSHOT = "2026-11-15"
SIX_MONTHS = "2027-05-16"
DEMAND_START = "2025-11-17"
DEMAND_END = "2026-11-15"
DEMAND_WEEKS = 52
DEMAND_WINDOW = "the 52 weeks ending 15 November 2026"
CRUISE_CUSTOMER = "CRU01"
CRUISE_SHIP = "2026-04-14"

ACTIVE_ITEM = """
    i.item_code NOT GLOB 'ZZ-*'
    AND i.item_code NOT GLOB 'FR-*'
    AND i.storage != 'FRESH'
    AND COALESCE(i.status, '') NOT IN ('DISC', 'Discontinued')
"""


def connect(path=DB):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_handled(conn):
    """The phone-order mark. Item code is the key.

    This is the only table the app writes. Inventory, sales, and purchase
    orders stay as they were loaded.
    """
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS handled (
            item_code TEXT PRIMARY KEY,
            handled INTEGER NOT NULL CHECK (handled IN (0, 1))
        )
        """
    )


def handled_codes(conn):
    """Item codes Dana has marked handled."""
    ensure_handled(conn)
    return {
        row["item_code"]
        for row in conn.execute("SELECT item_code FROM handled WHERE handled = 1")
    }


def set_handled(conn, item_code, handled):
    """Mark a known item handled or not. An unknown code returns None."""
    ensure_handled(conn)
    found = conn.execute(
        "SELECT item_code FROM items WHERE item_code = ?",
        (item_code,),
    ).fetchone()
    if found is None:
        return None
    conn.execute(
        """
        INSERT INTO handled (item_code, handled) VALUES (?, ?)
        ON CONFLICT(item_code) DO UPDATE SET handled = excluded.handled
        """,
        (item_code, 1 if handled else 0),
    )
    return {"item_code": item_code, "handled": bool(handled)}


def _iso(column):
    return (
        f"CASE WHEN {column} LIKE '____-__-__' THEN {column} "
        f"WHEN {column} LIKE '__/__/____' THEN "
        f"substr({column}, 7, 4) || '-' || substr({column}, 1, 2) || '-' "
        f"|| substr({column}, 4, 2) END"
    )


def _rows(conn, sql, params=()):
    conn.row_factory = sqlite3.Row
    return [dict(row) for row in conn.execute(sql, params)]


def active_items(conn):
    """Frozen items still bought. Dead codes, discontinued, and fresh stay off."""
    return _rows(
        conn,
        f"""
        SELECT i.item_code, i.description, i.sell_uom, i.vendor_code,
               v.lead_time_days
        FROM items i
        LEFT JOIN vendors v ON v.vendor_code = i.vendor_code
        WHERE {ACTIVE_ITEM}
        ORDER BY i.item_code
        """,
    )


def sellable_on_hand(conn):
    """Sellable quantity in the item's sell unit, on the 15 November night.

    NB, PVD, and HCS count. Quantity above zero counts. A lot in another
    unit stays out of the total and is returned as flagged_qty.
    """
    return _rows(
        conn,
        f"""
        SELECT i.item_code,
               COALESCE(SUM(CASE
                   WHEN h.uom = i.sell_uom AND CAST(h.qty AS REAL) > 0
                   THEN CAST(h.qty AS REAL) ELSE 0 END), 0) AS qty,
               COALESCE(SUM(CASE
                   WHEN h.uom != i.sell_uom AND CAST(h.qty AS REAL) > 0
                   THEN CAST(h.qty AS REAL) ELSE 0 END), 0) AS flagged_qty
        FROM items i
        LEFT JOIN inventory_on_hand h
          ON h.item_code = i.item_code
         AND h.snapshot_date = ?
         AND h.location IN ('NB', 'PVD', 'HCS')
        WHERE {ACTIVE_ITEM}
        GROUP BY i.item_code
        ORDER BY i.item_code
        """,
        (SNAPSHOT,),
    )


def open_sales_qty(conn):
    """OPEN sales quantity already promised, by active item."""
    return _rows(
        conn,
        f"""
        SELECT i.item_code, COALESCE(SUM(s.qty), 0) AS qty
        FROM items i
        LEFT JOIN sales_lines s
          ON s.item_code = i.item_code
         AND s.status = 'OPEN'
         AND s.qty > 0
        WHERE {ACTIVE_ITEM}
        GROUP BY i.item_code
        ORDER BY i.item_code
        """,
    )


def inbound_qty(conn):
    """Still due on Open purchase orders: ordered minus received.

    A past expected_date stays in the sum. Received, closed, and cancelled
    lines do not.
    """
    return _rows(
        conn,
        f"""
        SELECT i.item_code,
               COALESCE(SUM(
                   CAST(p.qty_ordered AS REAL) - CAST(p.qty_received AS REAL)
               ), 0) AS qty
        FROM items i
        LEFT JOIN purchase_orders p
          ON p.item_code = i.item_code
         AND p.status = 'Open'
        WHERE {ACTIVE_ITEM}
        GROUP BY i.item_code
        ORDER BY i.item_code
        """,
    )


def demand_qty(conn):
    """Invoiced demand in the 52 weeks ending 15 November 2026.

    Positive quantity, positive unit price. The Atlantic Star lines shipped
    14 April 2026 stay out. Samples, credits, and cancelled lines stay out.
    """
    ship = _iso("s.ship_date")
    return _rows(
        conn,
        f"""
        SELECT i.item_code, COALESCE(SUM(s.qty), 0) AS qty
        FROM items i
        LEFT JOIN sales_lines s
          ON s.item_code = i.item_code
         AND s.status = 'INVOICED'
         AND s.qty > 0
         AND CAST(s.unit_price AS REAL) > 0
         AND NOT (s.customer_code = ? AND {ship} = ?)
         AND {ship} >= ?
         AND {ship} <= ?
        WHERE {ACTIVE_ITEM}
        GROUP BY i.item_code
        ORDER BY i.item_code
        """,
        (CRUISE_CUSTOMER, CRUISE_SHIP, DEMAND_START, DEMAND_END),
    )


def positions(conn):
    """One row per active item. needs_order is false when demand is zero."""
    on_hand = {row["item_code"]: row for row in sellable_on_hand(conn)}
    spoken = {row["item_code"]: row["qty"] for row in open_sales_qty(conn)}
    coming = {row["item_code"]: row["qty"] for row in inbound_qty(conn)}
    demanded = {row["item_code"]: row["qty"] for row in demand_qty(conn)}
    rows = []
    for item in active_items(conn):
        code = item["item_code"]
        sellable = float(on_hand[code]["qty"])
        open_qty = float(spoken[code])
        inbound = float(coming[code])
        demand = float(demanded[code])
        position = sellable - open_qty + inbound
        lead_days = item["lead_time_days"]
        if demand <= 0 or lead_days is None:
            cover = None
            order = False
        else:
            cover = position / (demand / DEMAND_WEEKS)
            order = cover < lead_days / 7
        rows.append(
            {
                "item_code": code,
                "description": item["description"],
                "sell_uom": item["sell_uom"],
                "vendor_code": item["vendor_code"],
                "lead_time_days": lead_days,
                "sellable_qty": sellable,
                "open_qty": open_qty,
                "inbound_qty": inbound,
                "position": position,
                "demand_qty": demand,
                "weeks_of_cover": cover,
                "needs_order": order,
                "flagged_qty": float(on_hand[code]["flagged_qty"]),
            }
        )
    return rows


def unit_mismatches(conn):
    """Lots whose unit is not the item sell unit. Quantity stays in that unit."""
    return _rows(
        conn,
        f"""
        SELECT h.item_code, h.location, h.lot_no,
               CAST(h.qty AS REAL) AS qty, h.uom
        FROM inventory_on_hand h
        JOIN items i ON i.item_code = h.item_code
        WHERE {ACTIVE_ITEM}
          AND h.snapshot_date = ?
          AND h.location IN ('NB', 'PVD', 'HCS')
          AND CAST(h.qty AS REAL) > 0
          AND h.uom != i.sell_uom
        ORDER BY h.item_code, h.location, h.lot_no
        """,
        (SNAPSHOT,),
    )


def stuck_lots(conn):
    """Lots inside six months of 16 Nov 2026, and Harbor lots with age in days.

    Age is days from received_date to 16 Nov 2026. Dead and fresh items stay off.
    """
    expiry = _iso("h.expiry_date")
    received = _iso("h.received_date")
    rows = _rows(
        conn,
        f"""
        SELECT i.item_code, i.description, h.location, h.lot_no,
               CAST(h.qty AS REAL) AS qty, h.uom,
               {expiry} AS expiry_date,
               {received} AS received_date
        FROM inventory_on_hand h
        JOIN items i ON i.item_code = h.item_code
        WHERE {ACTIVE_ITEM}
          AND h.snapshot_date = ?
          AND h.location IN ('NB', 'PVD', 'HCS')
          AND CAST(h.qty AS REAL) > 0
          AND (
                ({expiry} IS NOT NULL AND {expiry} <= ?)
                OR h.location = 'HCS'
          )
        ORDER BY i.item_code, h.lot_no
        """,
        (SNAPSHOT, SIX_MONTHS),
    )
    today = date.fromisoformat(TODAY)
    out = []
    for row in rows:
        received_on = (
            date.fromisoformat(row["received_date"]) if row["received_date"] else None
        )
        expiry_on = row["expiry_date"]
        out.append(
            {
                "item_code": row["item_code"],
                "description": row["description"],
                "location": row["location"],
                "lot_no": row["lot_no"],
                "qty": row["qty"],
                "uom": row["uom"],
                "expiry_date": expiry_on,
                "inside_six_months": bool(expiry_on and expiry_on <= SIX_MONTHS),
                "received_date": row["received_date"],
                "age_days": (today - received_on).days if received_on else None,
            }
        )
    out.sort(
        key=lambda row: (
            not row["inside_six_months"],
            -(row["age_days"] if row["age_days"] is not None else -1),
            row["expiry_date"] or "",
            row["item_code"],
            row["lot_no"],
        )
    )
    return out


def item_lots(conn, item_code):
    """Positive lots on the 15 November night at NB, PVD, and HCS.

    in_on_hand is true only when the lot unit is the item's sell unit.
    inside_six_months uses expiry_date against 16 May 2027. age_days is
    days from received_date to 16 November 2026.
    """
    expiry = _iso("h.expiry_date")
    received = _iso("h.received_date")
    rows = _rows(
        conn,
        f"""
        SELECT h.location, h.lot_no, CAST(h.qty AS REAL) AS qty, h.uom,
               {expiry} AS expiry_date,
               {received} AS received_date,
               i.sell_uom
        FROM inventory_on_hand h
        JOIN items i ON i.item_code = h.item_code
        WHERE h.item_code = ?
          AND h.snapshot_date = ?
          AND h.location IN ('NB', 'PVD', 'HCS')
          AND CAST(h.qty AS REAL) > 0
        ORDER BY h.location, h.lot_no
        """,
        (item_code, SNAPSHOT),
    )
    today = date.fromisoformat(TODAY)
    out = []
    for row in rows:
        received_on = (
            date.fromisoformat(row["received_date"]) if row["received_date"] else None
        )
        expiry_on = row["expiry_date"]
        out.append(
            {
                "location": row["location"],
                "lot_no": row["lot_no"],
                "qty": row["qty"],
                "uom": row["uom"],
                "expiry_date": expiry_on,
                "received_date": row["received_date"],
                "inside_six_months": bool(expiry_on and expiry_on <= SIX_MONTHS),
                "age_days": (today - received_on).days if received_on else None,
                "in_on_hand": row["uom"] == row["sell_uom"],
            }
        )
    return out


def open_sales_lines(conn, item_code):
    """OPEN lines with a positive quantity. That quantity is spoken for."""
    ship = _iso("ship_date")
    return _rows(
        conn,
        f"""
        SELECT order_no, line_no, customer_code, customer_name,
               {ship} AS ship_date, qty, uom
        FROM sales_lines
        WHERE item_code = ?
          AND status = 'OPEN'
          AND qty > 0
        ORDER BY ship_date, order_no, line_no
        """,
        (item_code,),
    )


def open_purchase_orders(conn, item_code):
    """Open purchase-order lines and the remainder still due.

    expected_before_today is true when expected_date is before 16 November
    2026. A past date stays in the remainder.
    """
    expected = _iso("expected_date")
    rows = _rows(
        conn,
        f"""
        SELECT po_no, line_no, {expected} AS expected_date,
               CAST(qty_ordered AS REAL) AS qty_ordered,
               CAST(qty_received AS REAL) AS qty_received,
               CAST(qty_ordered AS REAL) - CAST(qty_received AS REAL) AS remainder,
               uom
        FROM purchase_orders
        WHERE item_code = ?
          AND status = 'Open'
        ORDER BY expected_date, po_no, line_no
        """,
        (item_code,),
    )
    for row in rows:
        row["expected_before_today"] = bool(
            row["expected_date"] and row["expected_date"] < TODAY
        )
    return rows


def left_out_of_demand(conn, item_code):
    """Sales lines for this item that do not count as weekly demand.

    Open lines are spoken for and stay out of this list. Cancelled lines,
    credits, zero-price samples, the cruise lines shipped 14 April 2026,
    and lines outside the 52-week window stay in it.
    """
    ship = _iso("s.ship_date")
    return _rows(
        conn,
        f"""
        SELECT s.order_no, s.line_no, s.customer_code, s.customer_name,
               {ship} AS ship_date, s.qty, s.uom, s.unit_price, s.status,
               CASE
                   WHEN s.status = 'CANCELLED' THEN 'cancelled'
                   WHEN s.qty < 0 THEN 'credit'
                   WHEN CAST(s.unit_price AS REAL) = 0 THEN 'sample'
                   WHEN s.customer_code = ? AND {ship} = ? THEN 'cruise'
                   ELSE 'outside window'
               END AS reason
        FROM sales_lines s
        WHERE s.item_code = ?
          AND NOT (s.status = 'OPEN' AND s.qty > 0)
          AND NOT (
                s.status = 'INVOICED'
            AND s.qty > 0
            AND CAST(s.unit_price AS REAL) > 0
            AND NOT (s.customer_code = ? AND {ship} = ?)
            AND {ship} >= ?
            AND {ship} <= ?
          )
        ORDER BY reason, ship_date, s.order_no, s.line_no
        """,
        (
            CRUISE_CUSTOMER,
            CRUISE_SHIP,
            item_code,
            CRUISE_CUSTOMER,
            CRUISE_SHIP,
            DEMAND_START,
            DEMAND_END,
        ),
    )


def needs_order(conn):
    """Active items whose cover is shorter than the vendor lead time."""
    return sorted(
        (row for row in positions(conn) if row["needs_order"]),
        key=lambda row: (row["weeks_of_cover"], row["item_code"]),
    )


NOTED_QUERIES = (
    (
        "open sales",
        """
        SELECT COUNT(*) AS rows, ROUND(SUM(qty), 1) AS qty
        FROM sales_lines
        WHERE status = 'OPEN'
        """,
    ),
    (
        "zero-price invoiced",
        """
        SELECT COUNT(*) AS rows, ROUND(SUM(qty), 1) AS qty
        FROM sales_lines
        WHERE status = 'INVOICED' AND CAST(unit_price AS REAL) = 0
        """,
    ),
    (
        "credits",
        """
        SELECT COUNT(*) AS rows, ROUND(SUM(qty), 1) AS qty
        FROM sales_lines
        WHERE status = 'INVOICED' AND qty < 0 AND order_no LIKE 'CM%'
        """,
    ),
    (
        "PO-260376 PAN-0709",
        """
        SELECT po_no, item_code, status, qty_ordered, qty_received,
               CAST(qty_ordered AS REAL) - CAST(qty_received AS REAL) AS still_due
        FROM purchase_orders
        WHERE po_no = 'PO-260376' AND item_code = 'PAN-0709'
        """,
    ),
)


def noted_counts(conn):
    """The four figures named in the notes."""
    conn.row_factory = sqlite3.Row
    found = []
    for name, sql in NOTED_QUERIES:
        found.append((name, dict(conn.execute(sql).fetchone())))
    return found
