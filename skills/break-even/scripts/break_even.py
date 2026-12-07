#!/usr/bin/env python3
"""Break-even calculator — how many sales pay for your AI tool.

Replicates the web calculator at
https://aitoolspay.com/tools/break-even-calculator/ exactly:
sales needed = ceil(tool cost / sale price); expected sales =
visitors x conversion rate; revenue = expected sales x sale price.
The conversion rate is the user's own input — 1% is only the
calculator's planning example, not a promised rate.

Worked examples (verified against the web calculator):
  $20 tool, $25 sale, 1,000 visitors, 1% -> needs 1 sale,
      expects 10.0 sales, $250.00 revenue, $230.00 over the cost
  $60 tool, $25 sale, 1,000 visitors, 1% -> needs 3 sales
      (2.4 rounded up), expects 10.0 sales, $250.00 revenue
  $20 tool, $2 sale, 100 visitors, 1%    -> needs 10 sales,
      expects 1.0 sale, $2.00 revenue, 1,000 visitors needed
  free tool                              -> needs 0 sales
"""
import argparse
import json
import math
from decimal import Decimal, ROUND_HALF_UP


def money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"),
                                         rounding=ROUND_HALF_UP)


def calculate(cost, price, visitors, conv_percent):
    if price <= 0:
        raise ValueError("sale price must be above $0")
    needed = 0 if cost <= 0 else math.ceil(cost / price)
    expected = visitors * (conv_percent / 100)
    revenue = expected * price
    visitors_needed = None
    if needed > 0 and conv_percent > 0:
        visitors_needed = math.ceil(needed / (conv_percent / 100))
    if cost <= 0:
        verdict = "free-tool"
    elif expected >= needed:
        verdict = "covers-cost"
    else:
        verdict = "does-not-cover-cost"
    return {
        "tool_cost_per_month": money(cost),
        "sale_price": money(price),
        "monthly_visitors": visitors,
        "conversion_rate_percent": conv_percent,
        "sales_needed_per_month": needed,
        "expected_sales_per_month": round(expected, 1),
        "expected_revenue_per_month": money(revenue),
        "surplus_over_cost": money(revenue - cost),
        "visitors_needed_per_month": visitors_needed,
        "verdict": verdict,
    }


def main(argv=None):
    p = argparse.ArgumentParser(
        description="How many sales a month pay for an AI tool, "
                    "from your own traffic and conversion rate.")
    p.add_argument("--cost", type=float, default=20,
                   help="tool cost per month in USD (default 20)")
    p.add_argument("--price", type=float, default=25,
                   help="price per sale in USD (default 25)")
    p.add_argument("--visitors", type=float, default=1000,
                   help="monthly visitors who see the offer "
                        "(default 1000)")
    p.add_argument("--conversion", type=float, default=1,
                   help="conversion rate in percent; 1 is a "
                        "planning example only (default 1)")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    if args.cost < 0 or args.visitors < 0 or args.conversion < 0:
        p.error("cost, visitors and conversion cannot be negative")
    try:
        r = calculate(args.cost, args.price, args.visitors,
                      args.conversion)
    except ValueError as e:
        p.error(str(e))
    if args.json:
        print(json.dumps(
            {k: (str(v) if isinstance(v, Decimal) else v)
             for k, v in r.items()}, indent=2))
        return 0
    needed = r["sales_needed_per_month"]
    if r["verdict"] == "free-tool":
        print("Sales needed to cover the tool: 0 — the tool is free.")
    else:
        print(f"Sales needed to cover the tool: {needed} "
              f"{'sale' if needed == 1 else 'sales'} per month.")
    print(f"At {args.visitors:g} visitors and "
          f"{args.conversion:g}% conversion you make about "
          f"{r['expected_sales_per_month']:.1f} sales, earning "
          f"about ${r['expected_revenue_per_month']} a month.")
    if r["verdict"] == "free-tool":
        print("A free tool always breaks even. The only cost is "
              "your time.")
    elif r["verdict"] == "covers-cost":
        print(f"Yes — it covers the cost, about "
              f"${r['surplus_over_cost']} more than the tool costs "
              f"each month, before your time and other costs.")
    elif args.conversion <= 0:
        print("Not yet — with a 0% conversion rate you make no "
              "sales. Raise the conversion rate above 0% to see "
              "how many visitors you would need.")
    else:
        shortfall = needed - r["expected_sales_per_month"]
        print(f"Not yet — about {shortfall:.1f} sale(s) short per "
              f"month. You need {r['visitors_needed_per_month']} "
              f"visitors a month at this conversion rate, or a "
              f"higher conversion rate, or a higher sale price.")
    print("Break-even means the tool pays for itself; it does not "
          "pay for your time.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
