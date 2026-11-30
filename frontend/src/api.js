async function read(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    throw new Error(response.status === 404 ? "not found" : "request failed");
  }
  return response.json();
}

export function getMonday() {
  return read("/monday");
}

export function getItem(code) {
  return read(`/items/${encodeURIComponent(code)}`);
}

export function setHandled(code, handled) {
  return read(`/items/${encodeURIComponent(code)}/handled`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ handled }),
  });
}
