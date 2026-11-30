"""Monday reads, item detail, and the handled mark over kestrel.db."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import position

UI_DIST = Path(__file__).resolve().parent / "frontend" / "dist"

app = FastAPI()


class HandledMark(BaseModel):
    handled: bool


def _num(value):
    if value is None:
        return None
    value = round(float(value), 4)
    if value == int(value):
        return int(value)
    return value


def _mismatch(lot):
    return {
        "location": lot["location"],
        "lot_no": lot["lot_no"],
        "qty": _num(lot["qty"]),
        "uom": lot["uom"],
    }


def _order_row(row, mismatches, handled):
    cover = row["weeks_of_cover"]
    return {
        "item_code": row["item_code"],
        "description": row["description"],
        "uom": row["sell_uom"],
        "on_hand": _num(row["sellable_qty"]),
        "spoken_for": _num(row["open_qty"]),
        "inbound": _num(row["inbound_qty"]),
        "weekly_demand": _num(row["demand_qty"] / position.DEMAND_WEEKS),
        "window": position.DEMAND_WINDOW,
        "weeks_of_cover": None if cover is None else _num(cover),
        "lead_time_days": row["lead_time_days"],
        "handled": handled,
        "unit_mismatch": mismatches,
    }


def payload(conn):
    mismatches = {}
    for lot in position.unit_mismatches(conn):
        mismatches.setdefault(lot["item_code"], []).append(_mismatch(lot))

    handled = position.handled_codes(conn)
    order = [
        _order_row(
            row,
            mismatches.get(row["item_code"], []),
            row["item_code"] in handled,
        )
        for row in position.positions(conn)
    ]
    stuck = [{**row, "qty": _num(row["qty"])} for row in position.stuck_lots(conn)]
    return {"as_of": position.TODAY, "order": order, "stuck": stuck}


def _lot(lot):
    return {
        "location": lot["location"],
        "lot_no": lot["lot_no"],
        "qty": _num(lot["qty"]),
        "uom": lot["uom"],
        "expiry_date": lot["expiry_date"],
        "received_date": lot["received_date"],
        "inside_six_months": lot["inside_six_months"],
        "age_days": lot["age_days"],
        "in_on_hand": lot["in_on_hand"],
    }


def _sale(line):
    return {
        "order_no": line["order_no"],
        "line_no": line["line_no"],
        "customer_code": line["customer_code"],
        "customer_name": line["customer_name"],
        "ship_date": line["ship_date"],
        "qty": _num(line["qty"]),
        "uom": line["uom"],
    }


def _po(line):
    return {
        "po_no": line["po_no"],
        "line_no": line["line_no"],
        "expected_date": line["expected_date"],
        "expected_before_today": line["expected_before_today"],
        "qty_ordered": _num(line["qty_ordered"]),
        "qty_received": _num(line["qty_received"]),
        "remainder": _num(line["remainder"]),
        "uom": line["uom"],
    }


def _left_out(line):
    return {
        "order_no": line["order_no"],
        "line_no": line["line_no"],
        "customer_code": line["customer_code"],
        "customer_name": line["customer_name"],
        "ship_date": line["ship_date"],
        "qty": _num(line["qty"]),
        "uom": line["uom"],
        "unit_price": _num(line["unit_price"]),
        "status": line["status"],
        "reason": line["reason"],
    }


def item_payload(conn, row):
    code = row["item_code"]
    mismatches = [
        _mismatch(lot)
        for lot in position.unit_mismatches(conn)
        if lot["item_code"] == code
    ]
    body = {
        "as_of": position.TODAY,
        **_order_row(row, mismatches, code in position.handled_codes(conn)),
    }
    body["lots"] = [_lot(lot) for lot in position.item_lots(conn, code)]
    body["open_sales"] = [
        _sale(line) for line in position.open_sales_lines(conn, code)
    ]
    body["open_purchase_orders"] = [
        _po(line) for line in position.open_purchase_orders(conn, code)
    ]
    body["left_out_of_demand"] = [
        _left_out(line) for line in position.left_out_of_demand(conn, code)
    ]
    return body


@app.get("/monday")
def get_monday():
    with position.connect() as conn:
        return payload(conn)


@app.put("/items/{item_code}/handled")
def put_handled(item_code: str, mark: HandledMark):
    with position.connect() as conn:
        saved = position.set_handled(conn, item_code, mark.handled)
        if saved is None:
            raise HTTPException(status_code=404, detail="unknown item")
        return saved


@app.get("/items/{item_code}")
def get_item(item_code: str):
    with position.connect() as conn:
        row = next(
            (
                item
                for item in position.positions(conn)
                if item["item_code"] == item_code
            ),
            None,
        )
        if row is None:
            raise HTTPException(status_code=404, detail="not on the Monday list")
        return item_payload(conn, row)


@app.get("/")
def ui():
    page = UI_DIST / "index.html"
    if not page.is_file():
        raise HTTPException(status_code=404, detail="UI is not built")
    return FileResponse(page)


_assets = UI_DIST / "assets"
if _assets.is_dir():
    app.mount("/assets", StaticFiles(directory=_assets), name="assets")
