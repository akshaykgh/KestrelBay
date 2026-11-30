# What this version leaves out

Monday, 16 November 2026, answers two questions for Dana: what runs out before a new order can arrive, and what she is stuck with. Walt stopped the rest. Fresh stays with her, Marco waits, and the purchase order is still written the way she writes it now.

The exports stay as they came out of BlueTide. The only thing the app writes is the "already ordered by phone" mark.

What to build after this boundary is in `README.next.md`.

## Out of scope

**Fresh.** Day-boat buying is daily and the boat delivers tomorrow. Six `FR-` items, storage `FRESH`, and vendor BBD (one day) are off the Monday list.

**Marco.** A customer calling for forty cases of 16/20s still means he walks over to Dana. The price list, the fuel surcharge, driver routes, and draft emails are after Dana. Walt said Dana first, and Dana and Walt both agreed to that playback.

**How many to buy.** Cover shorter than the lead time means place the order. It does not say how many cases. Her cushion is about two extra weeks on Vietnam and Chile, and about one week on Canada and the other domestic frozen. That cushion is how she sizes the order. It is not in the comparison, and it is not stored.

**A purchase order.** Phone orders sit outside BlueTide until the vendor confirms, which can take a week. She can mark the item handled so Monday does not tell her to order it again. The mark is not a PO, and it does not add quantity to what is coming in.

**Cleaning the exports.** Items, on-hand, a year of sales, purchase orders, and vendors are read as BlueTide sent them. Nobody fixes the files first.

## Left out of the count

These stay out so the screen counts sellable stock and real demand.

| Left out | Why |
| --- | --- |
| QA-HOLD and DAMAGED | Not sellable. QA-HOLD sometimes comes back. Until it does, it is not inventory. |
| ZZ codes, DISC, and Discontinued | Dead items, including ZZ-SCL-0002, which is marked Active. A blank status stays active. |
| The 14 November night | The on-hand file has two nights. Monday uses the 15 November snapshot only. |
| Zero and negative lots | Not stock she can sell. Three `ADJ-` lots are negative. |
| Transfers | INT01, TRANSFER - PVD, is a building move. Those rows are already absent from `sales_lines`. |
| Samples | Invoiced lines with a zero price. |
| Credits | 76 invoiced rows, order numbers starting with CM, negative quantity. They stay in the table, stay out of demand, and are not added back to inventory. |
| Cancelled sales, and received, closed, or cancelled POs | Not demand, and not inbound. |
| Atlantic Star, 14 April 2026 | One cruise order, SHR-1620 for 330 and SHR-2125 for 240. Kept in the table, left out of the weekly rate. |
| Open sales, as demand | Those 180 lines are spoken for. They come off what she can sell. They are not past demand. |
| Lots in the wrong unit | CAL-RING 132 LB at New Bedford, LOB-T56 220 LB at New Bedford, and LOB-T56 160 LB at Providence. The item sells cases. `pack_size` will not convert them, so they stay in pounds and off the case total. |

Demand is invoiced lines with a positive quantity and a positive price, over the 52 weeks ending 15 November 2026. A flat rate is used on purpose. Last month is October, and October will not show a run-out in March. There is no holiday uplift.

Lead time is Dana's number when the vendor sheet disagrees: 11 weeks for Bien Xanh (the sheet still says 8), 6 weeks for Chile (the sheet is blank), 2 weeks for Canada. Alaska stays at 28 days and Maine lobster at 3 weeks, because she did not give those.

Harbor stock is sellable. The stuck list is every Harbor lot, plus any lot in any building whose expiry is on or before 16 May 2027. She never put a number on "long." Ninety days, received on or before 18 August 2026, was the working definition and is not what the screen uses. `received_date` can overstate time at Harbor when the lot sat in New Bedford first.
