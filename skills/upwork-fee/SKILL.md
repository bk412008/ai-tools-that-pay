---
name: upwork-fee
description: Work out what an Upwork contract actually pays after the per-contract freelancer service fee (0-15% since May 2025, not flat 10%), Connects at $0.15 each, and the withdrawal fee — plus what the client pays with the 5% marketplace fee, and what to bill to keep a target amount. Use when someone asks how much Upwork takes, what they keep from a contract or hourly rate, or what to charge on Upwork to take home a given amount.
---

# Upwork Fee

"Upwork takes 10%" has been wrong since May 2025. Every new contract
gets its own freelancer service fee between 0% and 15%, shown on the
proposal or offer before you accept it and fixed for the life of that
contract; contracts formed before May 2025 keep the old flat 10%. The
rate on your own offer matters more than the headline rate: on $4,000
billed, 15% pays $300 less than 10%.

## Use the script — do not do the maths by hand

```bash
python3 scripts/upwork_fee.py --billed 4000 --fee 15 --connects 10 --withdraw paypal
```

Flags (defaults are the web calculator's worked example):

- `--billed`: amount billed to the client in USD — fixed price, or hourly rate × hours (default 1000).
- `--fee`: service fee % on this contract, copied from the proposal or offer (default 10 — a planning figure only; a new contract can be anywhere from 0% to 15%, pre-May-2025 contracts are 10% flat).
- `--connects`: Connects spent applying, at $0.15 each; a typical proposal costs 10–16 ($1.50–$2.40) (default 0).
- `--withdraw`: `ach` US bank free, `local` $0.99, `paypal` PayPal/Payoneer $2.00, `ach-nonus` US bank with non-US tax address $2.99 (default `ach`). Per transfer, so batching payments pays the fee once.
- `--target`: take-home target in USD; the script works backwards to what you must bill to keep it (default 900).
- `--json`: machine-readable output.

## The formula

Same as the web calculator — the script replicates it exactly:

1. Service fee = amount billed × contract fee %. It applies to everything billed: hourly, fixed-price, bonuses and expenses.
2. Connects cost = Connects spent × $0.15.
3. Take-home = billed − service fee − Connects cost − withdrawal fee.
4. Client pays = billed × 1.05 (the separate 5% client marketplace fee; the client's one-time contract initiation fee of $0.99–$14.99 on the first payment is the client's cost and is not in the maths).
5. Bill to keep a target = (target + Connects cost + withdrawal fee) ÷ (1 − fee %).

Fee rules checked November 21, 2026, from Upwork Help and Upwork's
10-Q filing of November 2, 2026. Re-check before quoting; your own
contract's rate is the one that counts.

## Worked examples (verified against the web calculator)

```bash
python3 scripts/upwork_fee.py
# $1,000 fixed price at 10%, no Connects, free US-bank withdrawal:
# -> service fee $100.00, take-home $900.00, keep $90.00 per $100,
#    client pays $1,050.00, bill $1,000.00 to keep $900

python3 scripts/upwork_fee.py --billed 4000 --fee 15 --connects 10 --withdraw paypal
# 80 hours at $50, 15% fee, 10 Connects ($1.50), PayPal ($2.00):
# -> service fee $600.00, take-home $3,396.50, client pays $4,200.00
```

## Rules

- Never quote "Upwork takes 10%" for a new contract. Ask for (or copy) the rate on the offer; without one, run 10% as a planning figure and say the real rate can be 0–15%, which is $50 per $1,000 either way.
- The fee is fixed for the life of the contract — it does not drop as the relationship grows. The old 20%/10%/5% sliding scale is gone.
- Direct Contracts (clients you bring to Upwork yourself) carry their own lower rates, separate from the 0–15% range — enter the rate from the Direct Contract offer.
- Income tax is not in the take-home figure. It is the freelancer's to handle; set aside 25–30% of every payment as a rule of thumb.
- To keep more per hour, raise the billed rate, not the hours: to keep $45/hour at a 10% fee, charge $50.

## Links

- Web calculator: https://aitoolspay.com/tools/upwork-fee-calculator/
- Standalone calculator: https://bk412008.github.io/ai-tools-that-pay/upwork-fee-calculator.html
- Channel: https://www.youtube.com/@PayWithAITools
- Freelance rate (what your hour has to earn before platform fees): https://aitoolspay.com/tools/freelance-rate-calculator/
