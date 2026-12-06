#!/usr/bin/env python3
"""Upwork fee calculator — what you keep after the service fee.

Upwork's freelancer service fee is no longer a flat 10%: since May 2025
every new contract gets its own rate from 0% to 15%, shown on the
proposal or offer and fixed for the life of that contract. Contracts
formed before May 2025 keep the old flat 10%. On top of the service fee
there are Connects ($0.15 each to apply), a per-transfer withdrawal
fee, and a separate 5% marketplace fee the client pays.

  service fee   = amount billed x contract fee %
  Connects cost = Connects spent x $0.15
  take-home     = billed - service fee - Connects cost - withdrawal fee
  client pays   = billed x 1.05
  bill to keep a target = (target + Connects + withdrawal) / (1 - fee %)

Money math uses Decimal with half-up rounding so the results match the
web calculator at https://aitoolspay.com/tools/upwork-fee-calculator/
exactly. Fee rules checked November 21, 2026 (Upwork Help and its
10-Q filing of November 2, 2026) — re-check before quoting.

Examples (both verified against the web calculator's worked examples):
  $1,000 billed, 10% fee, no Connects, free US-bank withdrawal
  -> service fee $100.00, take-home $900.00, keep $90.00 per $100,
     client pays $1,050.00, bill $1,000.00 to keep $900
  $4,000 billed (80 h x $50), 15% fee, 10 Connects, PayPal withdrawal
  -> service fee $600.00, Connects $1.50, withdrawal $2.00,
     take-home $3,396.50
"""
import argparse
import json
from decimal import Decimal, ROUND_HALF_UP

CONNECT_PRICE = Decimal("0.15")
CLIENT_FEE = Decimal("0.05")
WITHDRAWAL = {
    "ach": (Decimal("0"), "Direct to US bank (ACH, US tax address)"),
    "local": (Decimal("0.99"), "Direct to local bank"),
    "paypal": (Decimal("2.00"), "PayPal or Payoneer"),
    "ach-nonus": (Decimal("2.99"),
                  "Direct to US bank (non-US tax address)"),
}


def D(value):
    return Decimal(str(value))


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate(billed, fee_pct, connects=0, withdraw="ach", target=900):
    billed, fee_pct, connects, target = D(billed), D(fee_pct), \
        D(connects), D(target)
    wd_fee, wd_name = WITHDRAWAL[withdraw]
    fee_amt = billed * fee_pct / 100
    conn_cost = connects * CONNECT_PRICE
    keep = billed - fee_amt - conn_cost - wd_fee
    per100 = keep / billed * 100 if billed > 0 else Decimal("0")
    client_pays = billed * (1 + CLIENT_FEE)
    bill_for_target = (target + conn_cost + wd_fee) / (1 - fee_pct / 100)
    total_fees = fee_amt + conn_cost + wd_fee
    return {
        "amount_billed": money(billed),
        "service_fee_pct": fee_pct,
        "service_fee": money(fee_amt),
        "connects": connects,
        "connects_cost": money(conn_cost),
        "withdrawal_fee": money(wd_fee),
        "withdrawal_method": wd_name,
        "take_home": money(keep),
        "keep_per_100_billed": money(per100),
        "client_pays": money(client_pays),
        "take_home_target": money(target),
        "bill_to_keep_target": money(bill_for_target),
        "total_fees": money(total_fees),
        "total_fees_pct_of_billed": (
            (total_fees / billed * 100).quantize(
                Decimal("0.1"), rounding=ROUND_HALF_UP)
            if billed > 0 else Decimal("0.0")),
        "upwork_collects_both_sides": money(fee_amt + billed * CLIENT_FEE),
    }


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Upwork take-home after the per-contract service "
                    "fee, Connects and withdrawal fee (USD).")
    p.add_argument("--billed", type=float, default=1000,
                   help="amount billed to the client, USD "
                        "(fixed price, or hourly rate x hours; "
                        "default 1000)")
    p.add_argument("--fee", type=float, default=10,
                   help="service fee %% on this contract, copied from "
                        "the proposal or offer (0-15 for contracts "
                        "since May 2025, 10 flat before; default 10 "
                        "is only a planning figure)")
    p.add_argument("--connects", type=float, default=0,
                   help="Connects spent applying, at $0.15 each "
                        "(a typical proposal costs 10-16; default 0)")
    p.add_argument("--withdraw", choices=sorted(WITHDRAWAL),
                   default="ach",
                   help="withdrawal method: ach = US bank, free; "
                        "local = $0.99; paypal = PayPal/Payoneer "
                        "$2.00; ach-nonus = US bank, non-US tax "
                        "address $2.99 (default ach)")
    p.add_argument("--target", type=float, default=900,
                   help="take-home target, USD — the script works "
                        "backwards to what you must bill to keep it "
                        "(default 900)")
    p.add_argument("--json", action="store_true",
                   help="print the result as JSON")
    args = p.parse_args(argv)
    for name in ("billed", "fee", "connects", "target"):
        if getattr(args, name) < 0:
            p.error(f"--{name} must be >= 0")
    if args.fee >= 100:
        p.error("--fee must be below 100 — at 100% nothing is left "
                "to keep, so no bill amount can reach a target")
    r = calculate(args.billed, args.fee, args.connects, args.withdraw,
                  args.target)
    if args.json:
        print(json.dumps({k: (str(v) if isinstance(v, Decimal) else v)
                          for k, v in r.items()}, indent=2))
        return 0
    lines = [
        f"Amount billed:            ${r['amount_billed']}",
        f"Upwork service fee:       ${r['service_fee']} "
        f"({r['service_fee_pct']}% of billed)",
        f"Connects cost:            ${r['connects_cost']} "
        f"({r['connects'].normalize():f} Connects at $0.15)",
        f"Withdrawal fee:           ${r['withdrawal_fee']} "
        f"— {r['withdrawal_method']}",
        f"You take home:            ${r['take_home']}",
        f"You keep per $100 billed: ${r['keep_per_100_billed']}",
        f"Your client pays:         ${r['client_pays']} "
        f"(billed + 5% marketplace fee)",
        f"To keep ${r['take_home_target']}, bill: "
        f"${r['bill_to_keep_target']}",
        f"Total fees on this contract: ${r['total_fees']} "
        f"({r['total_fees_pct_of_billed']}% of billed). Upwork "
        f"collects about ${r['upwork_collects_both_sides']} across "
        f"both sides (your service fee plus the client marketplace "
        f"fee).",
        "Remember: the rate on your own offer is the one that "
        "counts — a new contract can be anywhere from 0% to 15%.",
    ]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
