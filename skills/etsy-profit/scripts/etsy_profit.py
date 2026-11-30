#!/usr/bin/env python3
"""Etsy profit calculator (US fee rates, checked Nov 21, 2026).

Fees per sale:
  listing fee       $0.20 per item sold (also charged again per unit sold
                    on a multi-quantity listing)
  transaction fee   6.5% of (item price + shipping charged to the buyer)
  payment processing 3% of (item price + shipping charged) + $0.25

Optional Offsite Ads fee (only when the buyer came from an Etsy ad):
  12% of the order for shops under $10,000/year, 15% for shops over
  $10,000/year, capped at $100. Off by default.

Money math uses Decimal with half-up rounding so the results match the
web calculator at https://aitoolspay.com/tools/etsy-profit-calculator/
exactly. Batch totals are computed from unrounded per-sale figures.

Examples (all verified against the video and the web calculator):
  $25 item, $6 shipping charged, $5 ship cost, $4 materials -> $18.61
  $25 item, free shipping, $5 ship cost, $4 materials     -> $13.18
  $31 item, free shipping, $5 ship cost, $4 materials     -> $18.61
"""
import argparse
import json
import sys
from decimal import Decimal, ROUND_HALF_UP

LISTING_FEE = Decimal("0.20")
TRANSACTION_RATE = Decimal("0.065")
PROCESSING_RATE = Decimal("0.03")
PROCESSING_FLAT = Decimal("0.25")
OFFSITE_CAP = Decimal("100")


def D(value):
    return Decimal(str(value))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate(price, ship_charged=0, ship_cost=0, materials=0, qty=1,
              offsite_ads=None):
    price, ship_charged = D(price), D(ship_charged)
    ship_cost, materials = D(ship_cost), D(materials)
    buyer_pays = price + ship_charged
    listing = LISTING_FEE
    transaction = TRANSACTION_RATE * buyer_pays
    processing = PROCESSING_RATE * buyer_pays + PROCESSING_FLAT
    offsite = Decimal("0")
    if offsite_ads:
        offsite = min(D(offsite_ads) / 100 * buyer_pays, OFFSITE_CAP)
    fees = listing + transaction + processing + offsite
    costs = ship_cost + materials
    profit = buyer_pays - fees - costs
    margin = (profit / buyer_pays * 100) if buyer_pays > 0 else Decimal("0")
    return {
        "buyer_pays": money(buyer_pays),
        "listing_fee": money(listing),
        "transaction_fee": money(transaction),
        "processing_fee": money(processing),
        "offsite_ads_fee": money(offsite),
        "total_fees": money(fees),
        "costs": money(costs),
        "profit_per_sale": money(profit),
        "margin_pct": margin.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP),
        "batch_qty": qty,
        "batch_revenue": money(buyer_pays * qty),
        "batch_fees": money(fees * qty),
        "batch_costs": money(costs * qty),
        "batch_profit": money(profit * qty),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description="Etsy profit per sale (US rates).")
    p.add_argument("--price", type=float, required=True,
                   help="sale price per item in USD")
    p.add_argument("--ship-charged", type=float, default=0,
                   help="shipping charged to the buyer (0 = free shipping)")
    p.add_argument("--ship-cost", type=float, default=0,
                   help="actual shipping cost you pay the carrier")
    p.add_argument("--materials", type=float, default=0,
                   help="materials + packaging cost per item")
    p.add_argument("--qty", type=int, default=1,
                   help="items in this batch (default 1)")
    p.add_argument("--offsite-ads", type=int, choices=[12, 15], default=None,
                   help="Offsite Ads rate 12 (<$10k/yr) or 15 (>=$10k/yr); "
                        "only when the buyer came from an Etsy ad")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    for name in ("price", "ship_charged", "ship_cost", "materials"):
        if getattr(args, name) < 0:
            p.error(f"--{name.replace('_', '-')} must be >= 0")
    if args.qty < 1:
        p.error("--qty must be >= 1")
    r = calculate(args.price, args.ship_charged, args.ship_cost,
                  args.materials, args.qty, args.offsite_ads)
    if args.json:
        print(json.dumps({k: (str(v) if isinstance(v, Decimal) else v)
                          for k, v in r.items()}, indent=2))
        return 0
    lines = [
        f"Buyer pays per sale:     ${r['buyer_pays']}",
        f"Listing fee:              ${r['listing_fee']}",
        f"Transaction fee (6.5%):   ${r['transaction_fee']}",
        f"Payment processing:       ${r['processing_fee']}",
    ]
    if r["offsite_ads_fee"] > 0:
        lines.append(f"Offsite Ads fee:          ${r['offsite_ads_fee']}")
    lines += [
        f"Total Etsy fees:          ${r['total_fees']}",
        f"Your costs:               ${r['costs']}",
        f"Net profit per sale:      ${r['profit_per_sale']}",
        f"Profit margin:            {r['margin_pct']}%",
    ]
    if r["batch_qty"] > 1:
        lines.append(
            f"Batch of {r['batch_qty']}: revenue ${r['batch_revenue']}, "
            f"fees ${r['batch_fees']}, costs ${r['batch_costs']}, "
            f"profit ${r['batch_profit']}, margin {r['margin_pct']}%.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
