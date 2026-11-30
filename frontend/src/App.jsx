import { useEffect, useState } from "react";
import { getMonday } from "./api";
import { longDate } from "./format";
import Item from "./Item.jsx";
import Monday from "./Monday.jsx";

export default function App() {
  const [monday, setMonday] = useState(null);
  const [error, setError] = useState("");
  const [tab, setTab] = useState("order");
  const [query, setQuery] = useState("");
  const [itemCode, setItemCode] = useState(null);

  useEffect(() => {
    getMonday()
      .then(setMonday)
      .catch(() => setError("Monday didn't load."));
  }, []);

  function markHandled(code, handled) {
    setMonday((current) => {
      if (!current) return current;
      return {
        ...current,
        order: current.order.map((row) =>
          row.item_code === code ? { ...row, handled } : row,
        ),
      };
    });
  }

  return (
    <div className="page">
      <header className="top">
        <p className="eyebrow">Kestrel Bay</p>
        {!itemCode && <h1>Monday</h1>}
        {monday && <p className="asof">{longDate(monday.as_of)}</p>}
        {!itemCode && (
          <p className="lede">
            What to order before it runs out, and what you're sitting on.
          </p>
        )}
      </header>

      {error && <p className="banner">{error}</p>}
      {!monday && !error && <p className="loading">Loading the Monday numbers…</p>}

      {monday && (
        <div hidden={itemCode != null}>
          <Monday
            data={monday}
            tab={tab}
            onTab={setTab}
            query={query}
            onQuery={setQuery}
            onOpen={setItemCode}
          />
        </div>
      )}

      {itemCode && (
        <Item
          key={itemCode}
          code={itemCode}
          onBack={() => setItemCode(null)}
          onHandled={markHandled}
        />
      )}
    </div>
  );
}
