#!/usr/bin/env python3
"""Amazon FBA profit calculator — net profit, margin, ROI, break-even.

Replicates the web calculator at
https://aitoolspay.com/tools/amazon-fba-profit-calculator/ exactly:

  referral fee  = max(price x category rate, $0.30) [+ $1.80 media closing]
                  clothing is tiered on the whole price:
                  5% up to $15, 10% $15-$20, 17% above $20
  FBA fee       = fulfilment fee x 1.035 (3.5% fuel/logistics surcharge)
  total fees    = referral + FBA with surcharge + storage/placement
  profit        = price - landed cost - total fees - ads - returns
  margin / ROI  = profit / price, profit / landed cost
  break-even    = (landed + FBA w/ surcharge + storage + ads + closing)
                  / (1 - referral rate - returns %)

Referral rates checked November 21, 2026 (Amazon published pricing).
The exact FBA fulfilment fee comes from Seller Central for the item's
size tier, weight and price band — this script takes it as an input,
it does not look it up. Selling plan ($39.99/mo Professional or
$0.99/item Individual) and long-term storage are NOT in per-unit profit.

Worked examples (verified against the web calculator):
  $29.99 home item, $8 landed, 15%, $3.68 FBA, $0.35 storage,
  $2 ads, 2% returns -> profit $10.73, margin 35.8%, ROI 134.2%,
  total fees $8.66, break-even $17.06
  $49.99 electronics, $20 landed, 8%, $4.20 FBA, $0.50 storage,
  $3 ads, 1% returns -> profit $17.64, margin 35.3%, fees $8.85
"""
import argparse
import json
from decimal import Decimal, ROUND_HALF_UP

SURCHARGE = Decimal("1.035")
MIN_REFERRAL = Decimal("0.30")
MEDIA_CLOSING = Decimal("1.80")
CATEGORIES = {
    "most": (Decimal("0.15"), Decimal("0"), "Most categories — 15%"),
    "electronics": (Decimal("0.08"), Decimal("0"),
                    "Electronics, computers — 8%"),
    "beauty-health-grocery": (Decimal("0.08"), Decimal("0"),
                              "Beauty, health, grocery — 8%"),
    "automotive-industrial": (Decimal("0.12"), Decimal("0"),
                              "Automotive, industrial — 12%"),
    "tires": (Decimal("0.10"), Decimal("0"), "Tires — 10%"),
    "clothing": (None, Decimal("0"),
                 "Clothing and accessories — tiered (5% / 10% / 17%)"),
    "media": (Decimal("0.15"), MEDIA_CLOSING,
              "Media — 15% + $1.80 closing fee"),
}


def D(value):
    return Decimal(str(value))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def pct1(value):
    return value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def calculate(price, cost, category="most", fba=Decimal("3.68"),
              storage=Decimal("0.35"), ads=Decimal("2"),
              returns_pct=Decimal("2")):
    price, cost, fba, storage, ads, returns_pct = (
        D(price), D(cost), D(fba), D(storage), D(ads), D(returns_pct))
    rate, closing, cat_name = CATEGORIES[category]
    if category == "clothing":
        if price <= 15:
            rate = Decimal("0.05")
        elif price <= 20:
            rate = Decimal("0.10")
        else:
            rate = Decimal("0.17")
    referral = max(price * rate, MIN_REFERRAL) if price > 0 else Decimal("0")
    referral_total = referral + closing
    fba_with = fba * SURCHARGE
    fees = referral_total + fba_with + storage
    returns_amt = price * returns_pct / 100
    profit = price - cost - fees - ads - returns_amt
    margin = profit / price * 100 if price > 0 else Decimal("0")
    roi = profit / cost * 100 if cost > 0 else Decimal("0")
    denom = 1 - rate - returns_pct / 100
    breakeven = ((cost + fba_with + storage + ads + closing) / denom
                 if denom > 0 else Decimal("0"))
    if price <= 0:
        verdict = ("Enter a sale price above 0 — with no price there "
                   "is no profit to calculate.")
    elif profit < 0:
        verdict = (f"This product loses ${money(-profit)} per unit at "
                   f"this price. You need at least ${money(breakeven)} "
                   "to break even — raise the price, cut the landed "
                   "cost, or pick a lower-fee category.")
    elif margin < 15:
        verdict = (f"A {pct1(margin)}% margin is thin for Amazon: one "
                   "bad returns month or higher ad spend wipes it out.")
    else:
        verdict = (f"A {pct1(margin)}% margin with "
                   f"{roi.quantize(Decimal('1'), rounding=ROUND_HALF_UP)}% "
                   "ROI on landed cost is workable — if the fees, ad "
                   "spend and return rate match your real numbers. "
                   "Confirm the FBA fee in Seller Central before "
                   "buying inventory.")
    return {
        "sale_price": money(price),
        "landed_cost": money(cost),
        "category": cat_name,
        "referral_rate_pct": rate * 100,
        "referral_fee": money(referral_total),
        "fba_fee_entered": money(fba),
        "fba_fee_with_surcharge": money(fba_with),
        "storage_placement": money(storage),
        "total_amazon_fees": money(fees),
        "amazon_fees_pct_of_price": (
            pct1(fees / price * 100) if price > 0 else None),
        "advertising_per_unit": money(ads),
        "returns_pct": returns_pct,
        "returns_allowance": money(returns_amt),
        "net_profit_per_unit": money(profit),
        "margin_pct": pct1(margin),
        "roi_on_landed_cost_pct": pct1(roi),
        "break_even_price": money(breakeven) if breakeven > 0 else None,
        "verdict": verdict,
    }


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Amazon FBA net profit, margin, ROI and "
                    "break-even price per unit (USD).")
    p.add_argument("--price", type=float, default=29.99,
                   help="sale price the customer pays, before sales "
                        "tax (default 29.99)")
    p.add_argument("--cost", type=float, default=8,
                   help="landed cost per unit: product + freight to "
                        "Amazon + prep (default 8)")
    p.add_argument("--category", choices=sorted(CATEGORIES),
                   default="most",
                   help="referral-fee category (default most = 15%%; "
                        "clothing is tiered 5/10/17%% by price; media "
                        "is 15%% + $1.80 closing fee)")
    p.add_argument("--fba", type=float, default=3.68,
                   help="FBA fulfilment fee per unit from Seller "
                        "Central; the 3.5%% surcharge is added "
                        "(default 3.68)")
    p.add_argument("--storage", type=float, default=0.35,
                   help="storage + inbound placement per unit "
                        "(default 0.35)")
    p.add_argument("--ads", type=float, default=2,
                   help="advertising spend per unit sold (default 2)")
    p.add_argument("--returns", type=float, default=2,
                   help="returns allowance, %% of price (default 2; "
                        "apparel often 10 or more)")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    for name in ("price", "cost", "fba", "storage", "ads", "returns"):
        if getattr(args, name) < 0:
            p.error(f"--{name} must be >= 0")
    r = calculate(args.price, args.cost, args.category, args.fba,
                  args.storage, args.ads, args.returns)
    if args.json:
        print(json.dumps(
            {k: (str(v) if isinstance(v, Decimal) else v)
             for k, v in r.items()}, indent=2))
        return 0
    lines = [
        f"Sale price:               ${r['sale_price']}",
        f"Landed cost:              ${r['landed_cost']}",
        f"Category:                 {r['category']}",
        f"Referral fee:             ${r['referral_fee']} "
        f"({r['referral_rate_pct']:.0f}% of price)",
        f"FBA fee + 3.5% surcharge: ${r['fba_fee_with_surcharge']} "
        f"(entered ${r['fba_fee_entered']})",
        f"Storage + placement:      ${r['storage_placement']}",
        f"Total Amazon fees:        ${r['total_amazon_fees']} "
        f"({r['amazon_fees_pct_of_price']}% of price)",
        f"Advertising per unit:     ${r['advertising_per_unit']}",
        f"Returns allowance:        ${r['returns_allowance']} "
        f"({r['returns_pct']}% of price)",
        f"Net profit per unit:      ${r['net_profit_per_unit']}",
        f"Margin:                   {r['margin_pct']}%",
        f"ROI on landed cost:       {r['roi_on_landed_cost_pct']}%",
        f"Break-even price:         ${r['break_even_price']}",
        r["verdict"],
        "Not included: selling plan ($39.99/mo Professional or "
        "$0.99/item Individual) and long-term storage.",
    ]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
