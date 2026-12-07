---
name: amazon-fba-profit
description: Work out Amazon FBA net profit per unit after the category referral fee (15% most categories, 8% electronics/beauty/health/grocery, tiered clothing, media plus $1.80 closing), the FBA fulfilment fee plus 3.5% fuel surcharge, storage, ads and returns — plus margin, ROI on landed cost, and the break-even price. Use when someone asks whether an Amazon product is profitable, what Amazon's fees take, or what price they need to break even on FBA.
---

# Amazon FBA Profit

Amazon's own fees alone take roughly 35–42% of a typical $25 item's
price before advertising. The referral fee is a percentage of the
total price set by category; the FBA fulfilment fee is a fixed amount
per unit by size tier, weight and price band, plus a 3.5% fuel and
logistics surcharge since April 2026. Run the numbers before buying
inventory, not after.

## Use the script — do not do the maths by hand

```bash
python3 scripts/amazon_fba_profit.py --price 29.99 --cost 8 --category most --fba 3.68 --storage 0.35 --ads 2 --returns 2
```

Flags (defaults are the web calculator's worked example):

- `--price`: sale price the customer pays, before sales tax (Amazon collects sales tax itself) (default 29.99).
- `--cost`: landed cost per unit — product + freight to Amazon + prep (default 8).
- `--category`: referral-fee category (default `most`). `most` 15%, `electronics` 8%, `beauty-health-grocery` 8%, `automotive-industrial` 12%, `tires` 10%, `clothing` tiered on the whole price (5% up to $15, 10% $15–$20, 17% above $20), `media` 15% + $1.80 closing fee. Minimum referral fee $0.30.
- `--fba`: FBA fulfilment fee per unit from Seller Central (Revenue Calculator or Fee Preview report for the item's ASIN/dimensions); the 3.5% surcharge is added by the script (default 3.68). The script does not look this fee up — never invent it.
- `--storage`: monthly storage spread per unit + inbound placement (about $0.21–$0.68/unit single-destination; Q4 storage rises sharply) (default 0.35).
- `--ads`: advertising spend per unit sold — total ad spend ÷ total units (default 2).
- `--returns`: returns allowance as % of price (default 2; apparel often 10 or more).
- `--json`: machine-readable output.

## The formula

Same as the web calculator — the script replicates it exactly:

1. Referral fee = max(price × category rate, $0.30), plus the $1.80 media closing fee where it applies.
2. FBA fee with surcharge = fulfilment fee × 1.035.
3. Total Amazon fees = referral + FBA with surcharge + storage/placement.
4. Net profit = price − landed cost − total fees − ads − (price × returns %).
5. Margin = profit ÷ price. ROI = profit ÷ landed cost.
6. Break-even price = (landed + FBA with surcharge + storage + ads + closing fee) ÷ (1 − referral rate − returns %). For clothing the rate changes with price, so break-even is an approximation — re-run at that price to confirm.

Referral rates checked November 21, 2026, from Amazon's published
pricing (sell.amazon.com/pricing). Re-check before quoting.

## Worked examples (verified against the web calculator)

```bash
python3 scripts/amazon_fba_profit.py
# $29.99 home item, $8 landed, 15%, $3.68 FBA, $0.35 storage,
# $2 ads, 2% returns:
# -> referral $4.50, FBA+surcharge $3.81, total fees $8.66 (28.9%),
#    profit $10.73, margin 35.8%, ROI 134.2%, break-even $17.06

python3 scripts/amazon_fba_profit.py --price 49.99 --cost 20 --category electronics --fba 4.20 --storage 0.50 --ads 3 --returns 1
# -> referral $4.00, FBA+surcharge $4.35, total fees $8.85,
#    profit $17.64, margin 35.3%
```

## Rules

- Never invent the FBA fulfilment fee. Ask for it from Seller Central, or state plainly that the result depends on the fee entered.
- A margin under 15% is thin for Amazon — one bad returns month or higher ad spend wipes it out. Say so.
- Not in the per-unit profit: the selling plan (Professional $39.99/month, Individual $0.99/item) and long-term/aged-inventory storage. Add them when totalling a month.
- Worked examples are not promises: real profit depends on actual fees, ad spend and return rate.

## Links

- Web calculator: https://aitoolspay.com/tools/amazon-fba-profit-calculator/
- Standalone calculator: https://bk412008.github.io/ai-tools-that-pay/amazon-fba-profit-calculator.html
- Channel: https://www.youtube.com/@PayWithAITools
- Etsy profit (the same maths for Etsy): https://aitoolspay.com/tools/etsy-profit-calculator/
