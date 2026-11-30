import { useState } from "react";
import {
  leadLabel,
  matches,
  needsOrder,
  num,
  place,
  qtyLabel,
  shortDate,
} from "./format";

export default function Monday({ data, tab, onTab, query, onQuery, onOpen }) {
  const [showRest, setShowRest] = useState(false);
  const urgentCount = data.order.filter(needsOrder).length;
  const windowText = data.order[0]?.window;

  return (
    <main>
      <div className="tabs" role="tablist" aria-label="Monday">
        <button
          type="button"
          role="tab"
          aria-selected={tab === "order"}
          className={tab === "order" ? "on" : ""}
          onClick={() => onTab("order")}
        >
          To order
          <span>{urgentCount}</span>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "stuck"}
          className={tab === "stuck" ? "on" : ""}
          onClick={() => onTab("stuck")}
        >
          Stuck with
          <span>{data.stuck.length}</span>
        </button>
      </div>

      <form className="find" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor="find">Find an item</label>
        <input
          id="find"
          type="search"
          value={query}
          placeholder="Code or name"
          onChange={(event) => onQuery(event.target.value)}
        />
      </form>

      {tab === "order" ? (
        <OrderList
          rows={data.order}
          query={query}
          windowText={windowText}
          showRest={showRest}
          onToggleRest={() => setShowRest((open) => !open)}
          onOpen={onOpen}
        />
      ) : (
        <StuckList lots={data.stuck} query={query} onOpen={onOpen} />
      )}
    </main>
  );
}

function OrderList({ rows, query, windowText, showRest, onToggleRest, onOpen }) {
  const visible = rows.filter((row) =>
    matches(query, row.item_code, row.description),
  );
  const urgent = visible.filter(needsOrder).sort(byCover);
  const rest = visible.filter((row) => !needsOrder(row)).sort(byCover);
  const searching = query.trim() !== "";
  const restOpen = showRest || searching || urgent.length === 0;

  return (
    <section aria-labelledby="order-heading">
      <h2 id="order-heading">Place an order</h2>
      <p className="note">
        Sellable stock, minus what is already spoken for, plus what is on the
        way. Cover shorter than the lead time means place the order.
        {windowText ? ` Demand is ${windowText}.` : ""}
      </p>

      {visible.length === 0 && <p className="empty">Nothing matches.</p>}
      {urgent.length === 0 && !searching && (
        <p className="empty">Nothing on this list needs an order.</p>
      )}
      <div className="stack">
        {urgent.map((row) => (
          <OrderCard key={row.item_code} row={row} onOpen={onOpen} />
        ))}
      </div>

      {rest.length > 0 && (
        <>
          {!searching && urgent.length > 0 && (
            <button type="button" className="texty" onClick={onToggleRest}>
              {restOpen
                ? "Hide items with enough cover"
                : `Show ${rest.length} ${rest.length === 1 ? "item" : "items"} with enough cover`}
            </button>
          )}
          {restOpen && (
            <div className="stack">
              {rest.map((row) => (
                <OrderCard key={row.item_code} row={row} onOpen={onOpen} />
              ))}
            </div>
          )}
        </>
      )}

      <p className="footnote">How many to put on the order is still your call.</p>
    </section>
  );
}

function byCover(a, b) {
  const left = a.weeks_of_cover ?? Number.POSITIVE_INFINITY;
  const right = b.weeks_of_cover ?? Number.POSITIVE_INFINITY;
  if (left !== right) return left - right;
  return a.item_code.localeCompare(b.item_code);
}

function OrderCard({ row, onOpen }) {
  const short = needsOrder(row);
  const tone = row.handled ? "handled" : short ? "short" : "";
  return (
    <button
      type="button"
      className={`card ${tone}`}
      onClick={() => onOpen(row.item_code)}
    >
      <span className="card-top">
        <span className="code">{row.item_code}</span>
        {short && !row.handled && <span className="tag order">Order</span>}
        {row.handled && <span className="tag handled">Handled</span>}
      </span>
      <span className="name">{row.description}</span>
      <span className="stats">
        <span><span className="k">On hand</span> {qtyLabel(row.on_hand, row.uom)}</span>
        <span><span className="k">Spoken for</span> {qtyLabel(row.spoken_for, row.uom)}</span>
        <span><span className="k">Coming in</span> {qtyLabel(row.inbound, row.uom)}</span>
      </span>
      <span className="cover">
        {row.weeks_of_cover == null
          ? "No demand in the window, so this is not a run-out."
          : `Cover ${num(row.weeks_of_cover)} weeks · lead time ${leadLabel(row.lead_time_days)}`}
      </span>
      {row.unit_mismatch.length > 0 && (
        <span className="mismatch">
          {row.unit_mismatch
            .map((lot) => `${qtyLabel(lot.qty, lot.uom)} at ${place(lot.location)}`)
            .join(", ")}{" "}
          not in the on-hand count.
        </span>
      )}
    </button>
  );
}

function StuckList({ lots, query, onOpen }) {
  const groups = [];
  for (const lot of lots) {
    if (!matches(query, lot.item_code, lot.description, lot.lot_no, lot.location, place(lot.location))) {
      continue;
    }
    let group = groups.find((item) => item.item_code === lot.item_code);
    if (!group) {
      group = {
        item_code: lot.item_code,
        description: lot.description,
        lots: [],
      };
      groups.push(group);
    }
    group.lots.push(lot);
  }

  return (
    <section aria-labelledby="stuck-heading">
      <h2 id="stuck-heading">Sitting on too much</h2>
      <p className="note">
        Lots inside six months of today, and every lot at Harbor. Age is days
        since the lot was received.
      </p>
      {groups.length === 0 && <p className="empty">Nothing matches.</p>}
      <div className="stack">
        {groups.map((group) => {
          const inside = group.lots.some((lot) => lot.inside_six_months);
          return (
            <button
              key={group.item_code}
              type="button"
              className={`card ${inside ? "stuck" : "harbor"}`}
              onClick={() => onOpen(group.item_code)}
            >
              <span className="card-top">
                <span className="code">{group.item_code}</span>
                {inside && <span className="tag stuck">Inside 6 months</span>}
              </span>
              <span className="name">{group.description}</span>
              <span className="lot-list">
                {group.lots.map((lot) => (
                  <span key={`${lot.location}-${lot.lot_no}`} className="lot">
                    <span>
                      {place(lot.location)} · {lot.lot_no} · {qtyLabel(lot.qty, lot.uom)}
                    </span>
                    <span className="when">
                      Expires {shortDate(lot.expiry_date)}
                      {lot.age_days != null ? ` · received ${lot.age_days} days ago` : ""}
                    </span>
                  </span>
                ))}
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
