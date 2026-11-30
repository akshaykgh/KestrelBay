const SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const LONG = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

const PLACES = {
  NB: "New Bedford",
  PVD: "Providence",
  HCS: "Harbor",
};

export function place(code) {
  return PLACES[code] || code;
}

function parts(iso) {
  if (!iso || !/^\d{4}-\d{2}-\d{2}$/.test(iso)) return null;
  const [year, month, day] = iso.split("-").map(Number);
  return { year, month, day };
}

export function longDate(iso) {
  const date = parts(iso);
  if (!date) return iso || "";
  return `${date.day} ${LONG[date.month - 1]} ${date.year}`;
}

export function shortDate(iso) {
  const date = parts(iso);
  if (!date) return "—";
  return `${date.day} ${SHORT[date.month - 1]} ${date.year}`;
}

export function num(value) {
  if (value == null || value === "") return "—";
  const text = String(value);
  return text.startsWith("-") ? `−${text.slice(1)}` : text;
}

export function qtyLabel(qty, uom) {
  const n = num(qty);
  if (uom === "CS") return `${n} ${qty === 1 ? "case" : "cases"}`;
  if (uom === "LB") return `${n} lb`;
  return `${n} ${uom || ""}`.trim();
}

export function needsOrder(row) {
  if (row.weeks_of_cover == null || row.lead_time_days == null) return false;
  return row.weeks_of_cover < row.lead_time_days / 7;
}

export function leadLabel(days, exact = false) {
  if (days == null) return "No lead time on the vendor";
  const weeks = days / 7;
  const weeksText = Number.isInteger(weeks)
    ? `${weeks} ${weeks === 1 ? "week" : "weeks"}`
    : null;
  if (exact && weeksText) return `${days} days (${weeksText})`;
  if (weeksText) return weeksText;
  return `${days} days`;
}

export function matches(query, ...fields) {
  const needle = query.trim().toLowerCase();
  if (!needle) return true;
  return fields.some((field) => String(field || "").toLowerCase().includes(needle));
}

export const REASONS = [
  ["sample", "Samples"],
  ["credit", "Credits"],
  ["cancelled", "Cancelled"],
  ["cruise", "Cruise one-off"],
  ["outside window", "Outside the 52 weeks"],
];

export function reasonLabel(reason) {
  return REASONS.find(([key]) => key === reason)?.[1] || reason;
}
