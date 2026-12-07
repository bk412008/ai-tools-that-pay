---
name: break-even
description: Work out how many sales a month pay for an AI tool subscription, from the tool cost, sale price, monthly visitors and conversion rate. Use when someone asks whether a paid AI tool is worth it, how many sales or clients cover a subscription, or how much traffic a break-even number needs.
---

# Break-Even

A $20 tool that needs one $25 sale a month to pay for itself is
cheap. The cost is rarely the problem — getting 100 visitors who
trust you enough to buy is the real work. This skill works out the
number from the user's own traffic and conversion rate, not from
anyone else's income claims.

## Use the script — do not do the maths by hand

```bash
python3 scripts/break_even.py --cost 20 --price 25 --visitors 1000 --conversion 1
python3 scripts/break_even.py --cost 60 --price 25 --json
```

Flags: `--cost` tool cost per month (default 20), `--price` price
per sale (default 25), `--visitors` monthly visitors who see the
offer (default 1000), `--conversion` conversion rate in percent
(default 1), `--json` machine-readable output.

Sales needed is the tool cost divided by the sale price, rounded
up — you cannot sell 0.4 of a product, so a $60 tool and a $25
sale need 3 sales, not 2.4.

## Worked examples (verified against the web calculator)

```bash
python3 scripts/break_even.py
# $20 tool, $25 sale, 1,000 visitors, 1%: needs 1 sale, expects
# 10.0 sales and $250.00 revenue — $230.00 over the tool cost

python3 scripts/break_even.py --cost 20 --price 2 --visitors 100
# A $2 prompt pack: needs 10 sales, expects 1.0, needs 1,000
# visitors a month at 1% conversion
```

Reference points at a $25 sale price and 1% conversion (tool
prices checked November 21, 2026; CapCut annual re-checked
December 7, 2026): ElevenLabs Starter $5/mo annual, Suno Pro $8
annual, Make Core $12 annual, OpusClip Pro $14.50 annual, CapCut
Pro $15.00 annual ($179.99/year), ChatGPT Plus $20 and Claude Pro
$20 monthly each break even on 1 sale a month, needing 100
visitors. Re-check tool prices before buying — they change and
vary by country.

## Rules

- 1% conversion is a planning example only, not a promised rate.
  New shops often see well under 1%; established shops with warm
  traffic can see 2–5%. Replace it with the user's real rate once
  they have 30 days of data, and say so when quoting a result.
- Break-even means the tool pays for itself. Worth it means it
  also pays for your time — a $20 tool that takes 10 hours a month
  to run costs more in time than in subscription.
- Doubling the conversion rate doubles sales without buying
  another tool: show the product working, answer the one question
  buyers ask before they buy, and make the first step free.
- For a service, use price per client instead of price per sale —
  the same maths, different label.

## Links

- Web calculator: https://aitoolspay.com/tools/break-even-calculator/
- Standalone calculator: https://bk412008.github.io/ai-tools-that-pay/break-even-calculator.html
- Channel: https://www.youtube.com/@PayWithAITools
