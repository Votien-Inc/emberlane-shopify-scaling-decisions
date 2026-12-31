# Business questions

The owner of Emberlane Home Co. wants to **scale the business further**. The first project ([emberlane-shopify-sales-analytics](https://github.com/Votien-Inc/emberlane-shopify-sales-analytics)) showed how the business performs today. The second ([emberlane-shopify-cac-analysis](https://github.com/Votien-Inc/emberlane-shopify-cac-analysis)) worked out what a new customer costs by channel. The third ([emberlane-shopify-ltv-analysis](https://github.com/Votien-Inc/emberlane-shopify-ltv-analysis)) worked out what a customer is worth once won. This repository brings cost and value together to answer the owner's real question: **where should the next dollar go, and how fast can we grow without losing money?**

## Tier 5: Scaling decisions

| # | Question | Why it matters for scaling |
|---|---|---|
| 26 | What is the ratio of LTV to CAC by channel and cohort, and which channels are above 3:1 on contribution margin? | Shows which channels are worth scaling. |
| 27 | How many months does it take to earn back the cost of acquiring a customer, by channel? | Cash flow limits growth: fast payback means spend can be reinvested sooner. |
| 28 | Which channels still have room to scale, and where do extra dollars start buying customers too expensively? | Diminishing-returns curves show the cost of the next customer, not the average one, which is what to budget on. |
| 29 | Did pausing Meta prospecting (August 2025) actually reduce new customers? How much of Meta's reported impact is real? | Tells you how much of a channel's credited customers it actually caused before you pour budget into it. |
| 30 | Did TikTok's cheaper first orders pay off once you look at how often those customers came back? Was cutting its budget the right call? | Shows how a channel can look cheap per customer while losing money over time. |
| 31 | How should next year's budget be split across channels to grow new customers by a target percentage while keeping a target LTV:CAC ratio? | Turns the analysis into a plan: what to spend, where and when, including how much to pull forward into Q4. |
| 32 | Is international (Canada, UK, Australia) worth investing in once currency, tax-inclusive pricing and shipping costs are counted? | A possible new growth market, or a margin drain. |
| 33 | What would raise LTV cheapest: retention emails and texts, refill products, bundles, or a higher free-shipping threshold? | A higher LTV lets you pay more per customer, which opens up channels that are too expensive today. |

## Key definitions

These are working definitions. Notebook 1 and the data dictionary record the final rules.

- **New customer:** a customer's first valid order (not cancelled, not wholesale, not a test), after duplicate accounts are merged. The rules are the same as in the earlier projects.
- **Acquisition channel:** the channel of the customer's first order (last click), as defined in the CAC project.
- **CAC (customer acquisition cost):** marketing spend divided by new customers, measured on Shopify's records, not the ad platforms' reported conversions. Blended CAC counts all marketing spend; channel CAC counts the spend attributable to that channel.
- **Contribution margin:** net revenue plus shipping charged, minus product cost, 3PL fulfilment and postage, and payment fees, as defined in the LTV project. Marketing spend is not deducted; it is the CAC side of the comparison.
- **LTV:CAC:** contribution-margin LTV at a stated horizon (for example 12 or 24 months) divided by CAC. 3:1 is the common rule of thumb for a channel worth scaling.
- **Payback period:** the number of months after the first order until a customer's cumulative contribution margin covers their CAC.
- **Marginal CAC:** the cost of the next new customer at a given spend level, read from a spend-response curve, as opposed to the average CAC.

## Data cut-off

The data runs from the store launch (1 December 2022) to 30 November 2026. Recent cohorts have less history, so long-horizon LTV and payback use only cohorts old enough to be measured.
