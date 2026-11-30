# Assumptions

## Snapshot date

Keep snapshot_date 2026-11-15. That night is 113 rows. The other night in the file is 2026-11-14 (115 rows). The Monday numbers use 2026-11-15 only.

From scripts/04_on_hand.py.

## Locations that are not sellable

QA-HOLD and DAMAGED are not sellable. The sellable locations on the 2026-11-15 night are NB, PVD, and HCS. HCS is Harbor, and that stock counts as sellable.

From scripts/04_on_hand.py.

## Dead item status, and fresh storage

DISC and Discontinued are dead. An item code starting with ZZ is dead too, including ZZ-SCL-0002, which is marked Active. Active, active, A, and a blank status stay active.

Storage FRESH is off the Monday list. Six items are storage FRESH, all of them FR- codes. Fresh stays with Dana.

From scripts/05_items.py.

## Sales status

INVOICED is history: 15,276 rows. CANCELLED is cancelled: 294 rows, and those rows stay out of demand. OPEN is already promised to a customer: 180 rows, about 3,002 qty. That qty comes off what she can sell.

From scripts/03_sales.py.

## Negative quantity and returns

A negative qty leaves the demand total unchanged. Returns are 76 invoiced rows, order numbers starting with CM, totaling -264.3. Those rows stay in the table and stay out of the sales total. A return is not added to inventory.

From scripts/03_sales.py.

## Purchase orders still inbound

Open is the only status still inbound: 16 lines. Received is 271 lines, Closed is 86, and Cancelled is 4. Those three stay out of inbound. Inbound quantity is qty_ordered minus qty_received. On PO-260376, item PAN-0709, that is 1,000 ordered minus 600 received, so 400 are still inbound.

expected_date is the date the vendor gave when Dana ordered. It is not the day the product arrives. Three open lines have expected_date before 2026-11-16, and those lines stay inbound.

From scripts/06_pos.py.

PO-260439 and PO-260445 each appear twice. line_no is still unchecked, so it is not settled whether each pair is two inbound lines.

## Lead time, and extra weeks of stock

When lead_time_days disagrees with Dana, use her number. Where she gave no number, use the sheet.

- BXE (Bien Xanh, Vietnam): the sheet says 56 days, which is 8 weeks. Dana said 10 to 12 weeks. Use 11 weeks.
- AFS (Chile): lead_time_days is blank. Dana said about 6 weeks. Use 6 weeks.
- MNP (Canada): the sheet says 14 days, which matches her about two weeks. Use 2 weeks.
- ASP (Alaska): the sheet says 28 days. Dana gave no Alaska number. Use 28 days.
- DLC (Maine lobster): the sheet says "2-3 wks", which is text. Dana gave no Maine number. Use 3 weeks.
- BBD (day boats): 1 day. This vendor is out, with the fresh items.
- HCS in the vendor file is Harbor Cold Storage, not a seafood supplier.

Extra stock is 2 weeks for Vietnam and Chile, and 1 week for Canada and the other domestic frozen.

From scripts/07_vendors.py. The extra weeks are Dana's cushion as written in the notes. No script stores them.

## Long stock at Harbor

Harbor charges by the pallet every month. Dana never put a number on "long." Long means an HCS lot whose received_date is on or before 2026-08-18, 90 days before 2026-11-16.

received_date is the date on the lot. It can overstate time at Harbor when the lot sat in New Bedford and was moved later. The six-month line is separate and uses expiry_date in every building.

No script stores this.

## Pack size that will not parse

When pack_size will not parse, the quantity stays in the unit already on the row, and the row gets flagged.

On the 2026-11-15 snapshot, three lots are LB while the item says CS. They stay in LB and get flagged: CAL-RING 132 LB at NB, LOB-T56 220 LB at NB, and LOB-T56 160 LB at PVD.

From scripts/08_uom.py.

The notes name those three lots and do not list every other pack_size string that fails to parse. `per lb` is settled as 1. The rest of that list is not settled.

Those three lots stay out of the case position. CAL-RING keeps 132 LB flagged, and LOB-T56 keeps 220 LB at NB plus 160 LB at PVD flagged. The case total does not add them.

## Demand window

The demand window is the 52 weeks ending 15 November 2026. That is ship_date from 2025-11-17 through 2026-11-15. Weekly demand is the quantity in that window divided by 52.

Dana's Excel pull is last month. On this Monday that month is October, and she said October is slow and will not show a run-out in March. The year she sent includes last Lent and last Christmas. The screen uses that one rate. It does not add a holiday uplift, and it does not turn the rate into a buy quantity.

Inside the window, demand is invoiced lines with a positive quantity and a positive unit price. The two CRU01 shrimp lines shipped 2026-04-14 stay out. Cancelled lines, zero-price samples, and negative credits stay out. Transfers are already absent from sales_lines. OPEN lines are spoken for, so they stay out of this rate.

An item with no demand quantity in this window is not a run-out.

Fifty-one ship dates are stored as MM/DD/YYYY. Those are read as month, day, year.

## Position

Position is sellable on hand, minus OPEN sales quantity, plus inbound. Sellable on hand is the 2026-11-15 night, locations NB, PVD, and HCS, quantity above zero, in the item's sell unit. Dead items and fresh items are off the list.

Weeks of cover are that position divided by weekly demand. The item needs an order when weeks of cover are shorter than the lead time on the vendor row. The extra weeks of stock are her cushion for how many to buy. This comparison leaves that cushion out, and it does not suggest a buy quantity.

From position.py.
