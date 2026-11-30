import { useEffect, useState } from "react";
import { getItem, setHandled } from "./api";
import {
  leadLabel,
  longDate,
  needsOrder,
  num,
  place,
  qtyLabel,
  reasonLabel,
  REASONS,
  shortDate,
} from "./format";

export default function Item({ code, onBack, onHandled }) {
  const [item, setItem] = useState(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const [openReason, setOpenReason] = useState(null);

  useEffect(() => {
    window.scrollTo(0, 0);
    let live = true;
    getItem(code)
      .then((row) => {
        if (live) setItem(row);
      })
      .catch(() => {
        if (live) setError("That item didn't load.");
      });
    return () => {
      live = false;
    };
  }, [code]);

  async function toggleHandled() {
    if (!item || saving) return;
    setSaving(true);
    setSaveError("");
    try {
      const saved = await setHandled(code, !item.handled);
      setItem({ ...item, handled: saved.handled });
      onHandled(code, saved.handled);
    } catch {
      setSaveError("Couldn't save that. The mark is unchanged.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="item">
      <button type="button" className="back" onClick={onBack}>
        Monday
      </button>
      {error && <p className="banner">{error}</p>}
      {!item && !error && <p className="loading">Opening {code}…</p>}
      {item && (
        <>
          <p className="eyebrow">{item.item_code}</p>
          <h1>{item.description}</h1>
          <p className={`verdict ${item.handled ? "ok" : needsOrder(item) ? "bad" : ""}`}>
            {verdict(item)}
          </p>

          <dl className="facts">
            <div>
              <dt>On hand</dt>
              <dd>{qtyLabel(item.on_hand, item.uom)}</dd>
            </div>
            <div>
              <dt>Spoken for</dt>
              <dd>{qtyLabel(item.spoken_for, item.uom)}</dd>
            </div>
            <div>
              <dt>Coming in</dt>
              <dd>{qtyLabel(item.inbound, item.uom)}</dd>
            </div>
            <div>
              <dt>A week</dt>
              <dd>
                {item.weekly_demand == null
                  ? "—"
                  : qtyLabel(item.weekly_demand, item.uom)}
              </dd>
            </div>
            <div>
              <dt>Weeks of cover</dt>
              <dd>{item.weeks_of_cover == null ? "—" : num(item.weeks_of_cover)}</dd>
            </div>
            <div>
              <dt>Lead time</dt>
              <dd>{leadLabel(item.lead_time_days, true)}</dd>
            </div>
          </dl>
          <p className="math">
            {num(item.on_hand)} on hand − {num(item.spoken_for)} spoken for +{" "}
            {num(item.inbound)} coming in.
            {item.window ? ` Demand is ${item.window}.` : ""}
          </p>

          <div className="action">
            <button type="button" className="handle" onClick={toggleHandled} disabled={saving}>
              {saving
                ? "Saving…"
                : item.handled
                  ? "Mark as not handled"
                  : "I've already ordered this"}
            </button>
            {item.handled && (
              <p>The phone order is not on a purchase order until the vendor confirms.</p>
            )}
            {saveError && <p className="banner">{saveError}</p>}
          </div>

          <section>
            <h2>What you have</h2>
            {item.lots.length === 0 && <p className="empty">No sellable lots on the 15 November night.</p>}
            <ul className="lines">
              {item.lots.map((lot) => (
                <li key={`${lot.location}-${lot.lot_no}`}>
                  <span className="who">
                    {place(lot.location)} · {lot.lot_no}
                  </span>
                  <span>{qtyLabel(lot.qty, lot.uom)}</span>
                  <span className="when">
                    Expires {shortDate(lot.expiry_date)}
                    {lot.age_days != null ? ` · received ${lot.age_days} days ago` : ""}
                    {lot.inside_six_months ? " · inside six months" : ""}
                    {lot.in_on_hand ? "" : " · not in the on-hand count"}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          <section>
            <h2>Spoken for · {qtyLabel(item.spoken_for, item.uom)}</h2>
            {item.open_sales.length === 0 && <p className="empty">No open sales.</p>}
            <ul className="lines">
              {item.open_sales.map((line) => (
                <li key={`${line.order_no}-${line.line_no}`}>
                  <span className="who">{line.customer_name}</span>
                  <span>{qtyLabel(line.qty, line.uom)}</span>
                  <span className="when">
                    {line.order_no} · ships {shortDate(line.ship_date)}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          <section>
            <h2>Coming in · {qtyLabel(item.inbound, item.uom)}</h2>
            {item.open_purchase_orders.length === 0 && (
              <p className="empty">No open purchase order.</p>
            )}
            <ul className="lines">
              {item.open_purchase_orders.map((line) => (
                <li key={`${line.po_no}-${line.line_no}`}>
                  <span className="who">{line.po_no}</span>
                  <span>{qtyLabel(line.remainder, line.uom)} still due</span>
                  <span className="when">
                    {qtyLabel(line.qty_ordered, line.uom)} ordered,{" "}
                    {qtyLabel(line.qty_received, line.uom)} received. Expected{" "}
                    {shortDate(line.expected_date)}
                    {line.expected_before_today
                      ? ", which is before today. Still coming."
                      : "."}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          <LeftOut item={item} openReason={openReason} setOpenReason={setOpenReason} />
          {item.as_of && <p className="footnote">As of {longDate(item.as_of)}.</p>}
        </>
      )}
    </main>
  );
}

function verdict(item) {
  const short = needsOrder(item);
  if (item.handled && short) {
    return "Cover is shorter than the lead time. Handled: you already ordered this by phone.";
  }
  if (item.handled) return "Handled. You already ordered this by phone.";
  if (short) return "Cover is shorter than the lead time. Place the order.";
  if (item.weeks_of_cover == null) {
    return "No demand in the last 52 weeks, so this is not a run-out.";
  }
  return "Cover is longer than the lead time.";
}

function LeftOut({ item, openReason, setOpenReason }) {
  const grouped = new Map();
  for (const line of item.left_out_of_demand) {
    if (!grouped.has(line.reason)) grouped.set(line.reason, []);
    grouped.get(line.reason).push(line);
  }
  const keys = [
    ...REASONS.map(([key]) => key).filter((key) => grouped.has(key)),
    ...[...grouped.keys()].filter((key) => !REASONS.some(([known]) => known === key)),
  ];

  return (
    <section>
      <h2>Left out of demand</h2>
      <p className="note">
        These sales lines are not in the weekly number. Open orders are spoken
        for, above.
      </p>
      {keys.length === 0 && <p className="empty">Nothing was left out.</p>}
      {keys.map((reason) => {
        const lines = grouped.get(reason);
        const qty = Math.round(lines.reduce((sum, line) => sum + line.qty, 0) * 10) / 10;
        const open = openReason === reason;
        return (
          <div key={reason} className="reason">
            <button
              type="button"
              className="reason-toggle"
              aria-expanded={open}
              onClick={() => setOpenReason(open ? null : reason)}
            >
              <span>{reasonLabel(reason)}</span>
              <span>
                {lines.length} {lines.length === 1 ? "line" : "lines"} · {num(qty)}
              </span>
            </button>
            {open && (
              <ul className="lines">
                {lines.map((line) => (
                  <li key={`${line.order_no}-${line.line_no}`}>
                    <span className="who">{line.customer_name}</span>
                    <span>{qtyLabel(line.qty, line.uom)}</span>
                    <span className="when">
                      {line.order_no} · {shortDate(line.ship_date)}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        );
      })}
    </section>
  );
}
