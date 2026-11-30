# Kestrel Bay

One screen for Dana Okafor. It answers the two questions Walt Brennan asked for: what will run out before a new order can get here, and what she is sitting on too much of.

**Today is 16 November 2026.** The kickoff was 10 November, and the BlueTide exports run through the 15 November snapshot. Expiry, cover, and lead time all use 16 November, not the computer's clock.

Dana buys frozen seafood for a New Bedford distributor. She used to pull on-hand and last month's sales into Excel and go line by line, converting cases and pounds in her head, because the BlueTide reports count stock she cannot sell. This app reads those exports as they came out of BlueTide and shows only sellable stock and real demand. If a number looks wrong, she can open the item and see the lots, the open orders, and the purchase orders behind it.

How many cases to put on the order is still her call. Fresh stays with her. Marco's questions wait.

## What the numbers mean

**Position** is sellable stock, minus what Marco has already booked and not shipped, plus what is still due on open purchase orders.

```
position = on hand − spoken for + coming in
weeks of cover = position ÷ weekly demand
```

Weekly demand is invoiced sales over the 52 weeks ending 15 November 2026, divided by 52. An item needs an order when weeks of cover are shorter than the vendor lead time. Zero demand is not a run-out. The screen does not suggest a buy quantity.

Lead time is Dana's number when the vendor sheet is wrong:

| Vendor | What she uses |
| --- | --- |
| Bien Xanh (Vietnam) | 11 weeks. The sheet still says 8. |
| Chile | 6 weeks. The sheet is blank. |
| Canada | 2 weeks. |
| Alaska | 28 days. She gave no other number. |
| Maine lobster | 3 weeks. The sheet says "2-3 wks". |

**Stuck with** is every lot whose expiry is on or before 16 May 2027, in any building, plus every lot at Harbor Cold Storage. Age is days since the lot was received. Harbor stock is still sellable. It is on this list because Harbor charges by the pallet.

The rules for what stays out of the count are in [README.scope.md](README.scope.md). The working notes are in [docs/assumptions.md](docs/assumptions.md).

## Run it

The API serves the built page and reads `kestrel.db`.

```bash
cd frontend
npm install
npm run build
cd ..
uvicorn app:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

For UI work, leave the API on port 8000 and run the Vite dev server. It proxies `/monday` and `/items` to the API.

```bash
cd frontend
npm run dev
```

That page is [http://127.0.0.1:5173](http://127.0.0.1:5173).

## The screen

The page is built for a laptop and a phone. The header says Kestrel Bay, the date, and the two questions. There are two tabs and a search box. Search matches an item code or name on either tab. On Stuck with, it also matches a lot number or a building name (New Bedford, Providence, Harbor).

### To order

The tab count is how many items have cover shorter than the lead time.

Those items are listed first, shortest cover at the top. Each card shows:

- the item code and name
- an **Order** tag when cover is shorter than the lead time
- on hand, spoken for, and coming in, in cases or pounds
- weeks of cover next to the lead time
- a note when a lot is in the wrong unit and is left out of the on-hand total (calamari rings and lobster tails received in pounds)

Items with enough cover sit behind **Show N items with enough cover**. The list opens on its own while she is searching, and when nothing on the filtered list needs an order. A line at the bottom says the order quantity is still her call.

A card she has already marked handled stays in this short list. The tag changes from Order to **Handled**, so she can see she called it in and does not order it again.

### Stuck with

The tab count is the number of lots, not items. Lots for the same item are grouped on one card.

A card is marked **Inside 6 months** when any of its lots expire on or before 16 May 2027. Harbor lots that still have more than six months left have no tag. Each lot line shows the building, lot number, quantity, expiry date, and how many days ago it was received.

### Item

Click a card to open the item. The button in the corner goes back to the same tab and the same search.

The first line is the verdict: place the order, already handled, cover is long enough, or there was no demand in the last 52 weeks so this is not a run-out.

Under that, six facts: on hand, spoken for, coming in, a week of demand, weeks of cover, and lead time in days and weeks. The next line is the arithmetic, so she can see the position without opening a spreadsheet.

**I've already ordered this** records a phone order. BlueTide does not get the PO until the vendor confirms, which can take a week, and without the mark she would order the same shrimp twice. The mark does not add quantity to what is coming in. **Mark as not handled** clears it. The mark is the only thing the app writes. If the save fails, the button says so and the mark stays as it was.

The rest of the page is why the number is what it is.

- **What you have.** Every positive lot on the 15 November night at New Bedford, Providence, and Harbor. Each line has the building, lot, quantity, expiry, days since received, and a note when the lot is inside six months. A lot in the wrong unit says it is not in the on-hand count.
- **Spoken for.** Open sales that have not shipped, with the customer, quantity, order number, and ship date. That stock is still in the building and is already promised.
- **Coming in.** Open purchase orders only. Each line shows what is still due (ordered minus received), what was ordered, what was received, and the date the vendor gave. A date before today stays on the list and says it is still coming. A partial, such as 600 of 1,000 received, counts only the remainder.
- **Left out of demand.** Sales lines that are not in the weekly number, grouped by reason: samples, credits, cancelled, the Atlantic Star cruise order, and lines outside the 52 weeks. Each group shows a line count and a quantity, and opens to the individual orders. Open orders are spoken for, above, so they are not in this list.

## How it is put together

BlueTide exports live in `data/` and are loaded into `kestrel.db` by the SQL in `sql/`. `position.py` is the ordering math: who is active, what is sellable, what is spoken for, what is inbound, the 52-week demand, weeks of cover, and the stuck lots. `app.py` is a small FastAPI app with three routes:

| Route | What it does |
| --- | --- |
| `GET /monday` | The order list and the stuck lots. |
| `GET /items/{item_code}` | One item, with lots, open sales, open POs, and the lines left out of demand. |
| `PUT /items/{item_code}/handled` | Sets or clears the phone-order mark. Body is `{ "handled": true }`. |

The UI is a React app in `frontend/`. `Monday.jsx` is the two tabs. `Item.jsx` is the detail page. `format.js` turns codes into words Dana uses: NB is New Bedford, CS is cases, and a lead time of 77 days is 11 weeks.

## What this version leaves out

Fresh, a suggested order quantity, a real purchase order, seasonality, and Marco's questions. The boundary is written out in [README.scope.md](README.scope.md). What to add next is in [README.next.md](README.next.md).

The customer conversation is [kickoff-call-transcript.md](kickoff-call-transcript.md). The requirements that came out of it are [docs/requirements.md](docs/requirements.md).
