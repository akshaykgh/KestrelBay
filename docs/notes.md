Customers
52 accounts. 46 restaurants, 4 grocery, 1 internal, and 1 cruise line.
INT01 TRANSFER - PVD, type INTERNAL, is not a customer. BlueTide cannot move
stock between buildings, so those movements are entered as sales to this account.
378 rows, 5,444 qty, all with a positive qty and a real price. Leave all of it
out of Dana's sales total.

CRU01 Atlantic Star Cruise Lines, type CRUISE, is a real customer. Two invoiced
rows on 2026-04-14, both shrimp: SHR-1620 for 330 and SHR-2125 for 240, 570 qty
in total. Marco said they ordered once, about six weeks of shrimp, and never
came back. Keep the rows. Leave that order out of the normal weekly sales number,
because it will not happen again.

Sales
15,750 rows. INVOICED 15,276 rows, CANCELLED 294, OPEN 180.
OPEN is about 3,002 qty, and the biggest open rows are December grocery orders
that have not shipped. Those cases are already promised, so they are not past demand
and they are not free to sell.
104 invoiced rows have unit_price 0. Those are the samples.
76 invoiced rows have a negative qty, totaling -264.3, order numbers starting with CM.
Those are the returns. They never show up as new stock in inventory_on_hand.
Cancelled rows stay out of demand.

On hand
The file has two nights: 2026-11-14 (115 rows) and 2026-11-15 (113 rows).
Dana said the export sometimes contains two nights. I'll use 2026-11-15 only.
Locations that night: NB, PVD, HCS, QA-HOLD, DAMAGED.
QA-HOLD and DAMAGED are not sellable. HCS is Harbor.
Four item codes start with ZZ. A few lots have qty 0, and three lots named ADJ-
have a negative qty. I won't treat those as stock she can sell.

Items
48 items. status is inconsistent: Active, active, A, blank, DISC, and Discontinued.
6 items are storage FRESH, all FR- codes. Dana said fresh is out.
DISC, Discontinued, and anything starting with ZZ are dead, including ZZ-SCL-0002,
which is marked Active. Blank status is not automatically dead.
pack_size is text, like "10 lb cs" and "6x2.2lb". sell_uom is CS for most items and LB
for salmon sides, pollock blocks, and the fresh fish.

Purchase orders
Received 271, Closed 86, Open 16, Cancelled 4.
Only Open is still coming. Inbound is qty_ordered minus qty_received.
One open line already has a partial receipt: PO-260376, PAN-0709, 1,000 ordered
and 600 received, so 400 are still out.
3 open lines have expected_date before 2026-11-16. Dana said that date is not updated
when a boat slips, so a past date does not mean it arrived.
PO-260439 and PO-260445 each appear twice. I'll check line_no before adding them twice.

Vendors
BXE, Bien Xanh, Vietnam, lead_time_days 56. That is 8 weeks. Dana said Vietnam is
10 to 12 weeks now, and the sheet still says the old number.
AFS, Chile, lead_time_days is blank. Dana said Chile is about 6 weeks.
MNP, Canada, 14 days. That matches her "about two weeks."
ASP, Alaska, 28 days. She didn't give me a separate number, so I'll keep 28.
DLC, Maine lobster, lead time is the text "2-3 wks", not a number.
BBD is the day boats, 1 day. Out, with the fresh items.
HCS in this file is Harbor Cold Storage, not a seafood supplier.

Units
On the Nov 15 snapshot, three lots are in LB while the item says CS:
CAL-RING 132 LB at NB, LOB-T56 220 LB at NB, and LOB-T56 160 LB at PVD.
I can't convert those from pack_size without guessing. They stay in LB and get flagged.

What I decided?
Use the Nov 15 snapshot only.
Skip QA-HOLD, DAMAGED, ZZ items, DISC, Discontinued, and FRESH.
Demand is INVOICED lines with a positive qty, excluding TRANSFER - PVD,
unit_price 0, and the April cruise shrimp. Negative returns stay in the table,
stay out of the sales total, and are not added to inventory.
OPEN sales qty is already promised, so it comes off what she can sell.
Inbound is open purchase orders, qty_ordered minus qty_received, even when expected_date is in the past.
Use expiry_date for the six-month line. pack_date is when it was packed, and Dana said the expiration date is on every lot.
HCS is Harbor. That stock is sellable, and it belongs on the stuck list when received_date is on or before 2026-08-18, 90 days before Monday.
An item with no ZZ code and no discontinued status stays active. A blank status is not enough to call it dead.
Lead time is Dana's when the sheet disagrees: 11 weeks for BXE, 6 weeks for AFS,
2 weeks for MNP, 28 days for ASP, 3 weeks for DLC.
Extra stock is 2 weeks on Vietnam and Chile, 1 week on Canada and the other domestic frozen.
Anything whose pack_size I can't read stays in its own unit.



