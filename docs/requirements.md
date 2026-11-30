# Requirements

Here's what Dana needs, before anyone opens the exports.

Kestrel Bay is a distributor in New Bedford. About forty active items, mostly frozen, sold to restaurants and a couple of small grocery chains. Dana Okafor does all the buying. Marco Ruiz runs sales. Walt Brennan wants one screen on Monday morning that says what to order and what they're stuck with, and it has to be right. Nobody trusts the BlueTide reports, because those reports count things that aren't really there.

Today Dana pulls on-hand and last month's sales, puts both in Excel, and goes line by line. It takes half the day. The reports don't agree with each other. Some lines are cases and some are pounds, so she converts in her head. A lot of the decision lives with her, not in the system. If it needs training, or it doesn't make sense within about a minute, she goes back to Excel. She uses it mostly on her laptop, sometimes on her phone. If a number looks wrong, she has to be able to open the item and see what she has, what she's selling, and what's coming.

## The two things on Monday morning

**What will run out before a new order could get here.** This is the one that hurts. Last December they ran out of 16/20 shrimp ten days before Christmas. She saw it coming, and she saw it too late. Shrimp from Vietnam is ten to twelve weeks door to door. Last month's sales says where she's been. It does not say that skipping this week means she's out in March.

The screen counts sellable stock, plus what is already on order, against real demand, over the real lead time. She can mark an item as already handled. When she orders by phone, the PO sits outside BlueTide until the vendor confirms, which can take a week. She looks at the report, thinks she needs shrimp, and she already ordered shrimp on Tuesday.

Open POs are what's coming. The quantities are right. The arrival date is whatever the vendor said when she ordered, and nobody updates it. She has open POs that say they arrived three weeks ago and are still on the water. A PO that had really arrived would have been received and closed. Some arrive in part. Her example was 600 of 1,000 cases received, with the PO left open for the other 400. That 400 is what's coming. Received and cancelled POs come out of the count.

She also checks Marco's orders that are booked and not shipped. That stock is spoken for, even though it's still in the building. When I played this back, the run-out was sellable stock plus what's already on order, over the real lead time, and she and Walt both said that was it. His open orders are part of how she works today. Whether the sales export even contains them is still open, below.

**What she's sitting on too much of.** Right now that's the Chilean salmon. She bought heavy over the summer because the price was good, and those lots are getting old. Frozen is good for eighteen to twenty-four months from the pack date. Nobody will take it with less than six months left. Once a lot is inside six months, she discounts it or dumps it. The expiration date is on every lot.

The other pile is long stock at Harbor Cold Storage. New Bedford fills up, overflow goes to Harbor, and Harbor charges by the pallet every month. Long stock sitting at Harbor is the worst case. She never put a number of months on "long."

For ordering, she has three buildings and they are one pile: New Bedford, a smaller building in Providence, and Harbor. She moves product around. Harbor matters on this second answer because of the cost.

## What to leave out of stock

If she can't sell it, it isn't inventory.

- **QA-HOLD.** Waiting on paperwork or a temperature check. Sometimes it passes and comes back. Until then it stays out.
- **DAMAGED.** Written off eventually. Same rule. Both of these show up as on hand in BlueTide. They're pretend locations, not buildings.
- **Dead items.** Anything starting with ZZ is from the old system, and they never deleted those. There is a discontinued status, and people don't always set it. Some items they just stopped buying. Those stay off the Monday list too.

The on-hand file runs nightly, and sometimes it has two nights in it. There's a date column. Count one night.

## What to leave out of sales

Real demand leaves these out.

- **Transfers.** BlueTide can't move stock between buildings, so New Bedford to Providence gets entered as a sale to a customer called "TRANSFER - PVD". That lands in her sales numbers. She filters the transfers out. Mostly.
- **Samples.** When Marco gives a chef product, he enters a zero-dollar order. That is not demand.

Returns are the third odd thing Marco named. Accounting enters a credit, and it shows up as a negative sale. The playback she agreed to named transfers and samples. Credits were not on that list. I want to see the rows before treating them as demand.

## What she knows that BlueTide doesn't

Walt's line: half of what they actually know lives in Dana's head. If she's out for two weeks, he's blind.

The real lead times:

- **Vietnam.** Shrimp and pangasius, including Bien Xanh. Ten to twelve weeks door to door. It used to be eight, and the vendor sheet in BlueTide still says eight for Bien Xanh.
- **Chile.** Salmon portions. About six weeks. She doesn't think that one is even in the system.
- **Canada.** Cod, haddock, and snow crab. About two weeks.

Pollock blocks come from Alaska. Lobster tails come from Maine. She didn't give a lead time for either.

Once she knows she needs something, how much is mostly gut. On imports she likes about two weeks of extra stock, because ships slip. Canada, less. That cushion is how she sizes the order. The screen's job is to show her the item in time to place it.

She also corrects the season in her head. Lent, from late February to Easter, is huge for white fish: cod, haddock, pollock, anything white. The holidays are crab, shrimp, and lobster tails. Summer is slower for frozen. Right now last month's sales is October, which is slow, and December won't be.

Last spring a cruise line took about six weeks of shrimp in one order and never came back. She knows that was a one-off. Left in the history, it looks like a normal run of shrimp.

And she converts units in her head, because the two reports can't share a line until she does. Salmon sides are catch weight, so every side weighs something different, and they're in pounds. The bulk pollock blocks are pounds too. Everything else is cases, mostly. Sometimes a vendor ships a case item in pounds and the warehouse receives it that way. Each lot has a unit column that says CS or LB. Pack size sits on the item as whatever someone typed, like "10 lb cs" or "4x2.5lb". It isn't a number.

## Out of scope

Fresh stays with her. She buys off the day boats every morning. That's daily, they deliver tomorrow, and she doesn't need help with it.

Marco waits. A customer calls wanting forty cases of 16/20s for Thursday, and he walks over to Dana to see if they have them and what to charge. There's a price list, roughly current, with the fuel surcharge mixed in. He'd also like route planning for the drivers and something that writes his emails. Walt stopped that. Dana first.

How many cases to put on the order stays her call, including that two-week cushion on imports. The screen answers the two questions above. The PO still gets written the way she writes it now.

The exports stay as they come out of BlueTide. Items, on-hand, a year of sales, POs, and vendors. Nobody cleans them up first.

## The date to treat as today

Monday, November 16, 2026. The kickoff was November 10, and the files run through the November 15 snapshot. Expiry, run-out, and lead times all use November 16.

## Questions I still need the exports to answer

1. How many nights are in the on-hand file, what the date column is called, and whether the latest night is the November 15 snapshot.
2. The location values for QA-HOLD, DAMAGED, New Bedford, Providence, and Harbor, and any other location that isn't sellable stock.
3. Whether each lot is CS or LB, and whether the same item shows up as both.
4. Whether each lot has an expiration date, a pack date, or both. The six-month line needs a date measured from November 16. Shelf life runs from the pack date, and she said the expiration date is on every lot.
5. The pack-size strings on the items, and which active items give no way to read pounds per case from that text. Salmon sides and the bulk pollock blocks should be the pound items.
6. How an item is identified so on-hand, sales, POs, and the item list can share a line.
7. Which items start with ZZ, whether a discontinued field exists and is filled in, and which other items have just gone quiet.
8. Which vendor supplies which item, the lead time BlueTide still has stored, and whether a Chile vendor is on the vendor list. Bien Xanh should still say eight weeks.
9. Every customer in the sales file that is a building transfer, starting from "TRANSFER - PVD".
10. How a sample is stored: zero price, zero quantity, an order type, or something else, and whether any real order is also zero dollars.
11. How a credit is stored: negative quantity, negative dollars, or both.
12. The cruise-line shrimp order from last spring: customer, item, date, and quantity.
13. Whether sales lines are cases, pounds, or mixed, and whether they carry a unit.
14. Whether the year of sales includes orders booked and not yet shipped, or history only. Spoken-for stock depends on those open orders actually being in the file.
15. The PO status values, and how a partial is stored, so the remainder is what counts as coming. Received and cancelled rows stay out.
16. The date columns on a PO, and which open POs already show an arrival date before November 16. Those are still inbound.
