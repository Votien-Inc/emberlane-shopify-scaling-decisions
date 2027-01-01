<h1 align="center">Emberlane Home Co.: Scaling Decisions</h1>

<p align="center">
<img src="reports/figures/q31_budget_split.png" width="900" alt="Next year's channel budget against the last 12 months">
</p>

<p align="center">
<b>Where a direct-to-consumer home-goods brand on Shopify should put its next marketing dollar (46.8K customers, Dec 2022 – Nov 2026). The business earns back 2.4 times what it spends on acquisition, but only pop-ups clear 3:1, Meta prospecting really causes 72% of the customers it's credited with, and TikTok loses money. Moving budget to Google and partners would buy today's customers for \$85K less, or 15% more customers for 23% more spend at 2.2:1.</b>
</p>

<p align="center">
<code>Python</code> · <code>pandas</code> · <code>Matplotlib</code> · <code>SciPy</code> · <code>Jupyter</code> · <code>LTV:CAC</code> · <code>Payback</code> · <code>Incrementality</code> · <code>Budget allocation</code>
</p>

---

## In 30 seconds: question → insight → action

| Business question | What the data shows | Recommended action |
|---|---|---|
| Which channels earn back their cost, and how fast? | On 24-month margin the business returns **2.4:1**. Only pop-ups clear 3:1 (3.7:1); Google returns 2.3:1, Meta 1.4:1 and **TikTok 0.8:1**. Pop-ups, Google and affiliates pay back on the first order; Meta takes 7 months. | Fund channels by margin LTV:CAC and payback, not platform-reported ROAS. |
| Where does extra spend stop paying? | No diminishing returns within the budgets run so far, but at the same spend a customer costs **7–14% more each year**. Google's next customer is still worth more than it costs; Meta's isn't. | Move growth money to Google; hold Meta. |
| Did the Meta pause and the TikTok cut work? | Meta prospecting caused about **72% of the customers credited to it**, so each caused customer costs \$72–84 against \$80 of margin. Cutting TikTok saved \$3,800 a month and **total new customers didn't fall**. | Trim Meta prospecting; keep TikTok off. |
| Is international worth investing in? | Margin per order is \$34 in Canada, \$25 in Australia and \$15 in the UK against \$52 in the US, lost mostly to unrecovered shipping and VAT/GST inside prices. The UK only just covers its CAC. | Fix shipping prices before spending abroad; Canada first. |
| What would raise LTV cheapest? | Emails and texts don't lift repeat rates, and raising free shipping to \$85 cut margin. **55% of orders are a single item**, and a second item adds \$28 of margin for \$2.50 more fulfilment. | Build bundles and second-item offers. |
| How should next year's budget be split? | **+15% new customers costs about \$599K (+23%) at 2.2:1**: double Google, grow partners by half, trim Meta by a sixth, stop TikTok. Q4 should get 30% of it. | Adopt the plan; ramp Google in steps and test it with a geo holdout. |

---

## 1. The problem

> *"We know what a customer costs and what they're worth. Now we need to decide: which channels deserve more money, how quickly does that money come back, did the changes we already made actually work, and what should next year's budget look like?"*

This is the fourth and last project in a series on Emberlane Home Co. The first, [emberlane-shopify-sales-analytics](https://github.com/Votien-Inc/emberlane-shopify-sales-analytics), built a dashboard showing how the business performs. The second, [emberlane-shopify-cac-analysis](https://github.com/Votien-Inc/emberlane-shopify-cac-analysis), worked out what a new customer costs by channel. The third, [emberlane-shopify-ltv-analysis](https://github.com/Votien-Inc/emberlane-shopify-ltv-analysis), worked out what a customer is worth. This one brings cost and value together to answer eight **scaling questions** (Q26–33): LTV:CAC and payback by channel, where extra spend stops paying, whether past budget changes worked, whether international markets are worth it, what would raise LTV cheapest, and how to split next year's budget.

The questions, definitions and data sources are in [docs/business_questions.md](docs/business_questions.md).

---

## 2. The data

| | |
|---|---|
| **Source** | Shopify orders, line items, products, refunds and customers; Meta, Google and TikTok ad reports; GA4 traffic; off-platform marketing costs; two 3PL warehouses' invoices; monthly FX rates (a synthetic dataset; see the [disclaimer](#data-disclaimer)) |
| **Time range** | December 2022 – November 2026 (4 years); every customer's first order is inside the data |
| **Markets** | US, Canada, UK and Australia, converted to USD and shown without sales tax |
| **After cleaning** | 81,740 valid orders · 46,805 new customers · $7.81M net revenue · $3.94M contribution margin · $1.85M marketing spend |

Column definitions are in the [data dictionary](docs/data_dictionary.md).

---

## 3. Approach

The raw exports are cleaned by [`src/build_tables.py`](src/build_tables.py), with the same rules as the earlier projects, where each rule is explained step by step. Notebook 1 runs it, confirms every total matches those projects, and builds the one new table this project needs.

| Notebook | What it does | Questions |
|---|---|---|
| [`01_analysis_tables`](notebooks/01_analysis_tables.ipynb) | Build the cleaned tables, check they match the earlier projects, and put each channel's spend, new customers and contribution-margin LTV side by side, month by month | Foundation |
| [`02_ltv_cac_and_payback`](notebooks/02_ltv_cac_and_payback.ipynb) | LTV:CAC by channel and cohort, and months to earn back acquisition cost | Q26, Q27 |
| [`03_spend_response`](notebooks/03_spend_response.ipynb) | Spend-response curves and marginal CAC by channel | Q28 |
| [`04_channel_tests`](notebooks/04_channel_tests.ipynb) | The August 2025 Meta prospecting pause and the TikTok budget cut, judged on customers and lifetime value | Q29, Q30 |
| [`05_international`](notebooks/05_international.ipynb) | Margin, LTV and CAC for Canada, the UK and Australia against the US | Q32 |
| [`06_ltv_levers`](notebooks/06_ltv_levers.ipynb) | What retention messaging, refill products, bundles and the free-shipping threshold are worth | Q33 |
| [`07_budget_plan`](notebooks/07_budget_plan.ipynb) | Next year's channel budget for a growth target at a target LTV:CAC | Q31 |

---

## 4. Results

LTV here is **contribution margin** per customer (after product cost, fulfilment, payment fees and refunds), and CAC is the channel's own spend per new customer on Shopify's records. Influencers are credited with customers who used their link or their discount code.

### LTV:CAC and payback · [notebook 2](notebooks/02_ltv_cac_and_payback.ipynb)

#### 1. Only pop-up events clear 3:1; the business as a whole runs at 2.4:1 (Q26)

![LTV:CAC by channel](reports/figures/q26_ltv_cac_by_channel.png)

On 24-month margin, pop-ups return **3.7:1** (3.2:1 with a share of support costs). Google (2.3:1) and affiliates (2.1:1) come next; influencers (1.7:1) and Meta (1.4:1) earn back their cost with little to spare. **TikTok returns 0.8:1**: its customers bring \$61 of margin in two years against a \$75 CAC.

| Campaign type (12-month margin) | CAC | LTV | LTV:CAC |
|---|---|---|---|
| Google brand search | \$26.63 | \$96.24 | 3.6 : 1 |
| Google Shopping / non-brand / Performance Max | \$41.77–46.07 | \$75.44–79.17 | 1.7–1.8 : 1 |
| Meta prospecting | \$56.00 | \$71.78 | 1.3 : 1 |
| Meta retargeting | \$130.88 | \$77.70 | **0.6 : 1** |

<details>
<summary>LTV:CAC by cohort</summary>

![LTV:CAC by cohort](reports/figures/q26_ltv_cac_by_cohort.png)

Each channel's 12-month ratio has stayed in a narrow band since launch (blended 1.8–2.2, Google 1.8–2.2, Meta 1.1–1.4, TikTok 0.7–0.8). Rising CAC hasn't pushed any channel across a threshold, but none has improved either.
</details>

#### 2. Pop-ups, Google and affiliates pay back on the first order; Meta takes 7 months; TikTok hasn't paid back (Q27)

![Payback curves](reports/figures/q27_payback_curves.png)

| Channel | CAC | First-order margin | Payback month | Fully loaded |
|---|---|---|---|---|
| Pop-up event | \$28.20 | \$61.05 | 0 (first order) | 0 |
| Affiliate | \$34.06 | \$40.69 | 0 | 0 |
| Google Ads | \$43.83 | \$53.27 | 0 | 0 |
| Influencer | \$49.24 | \$37.98 | 7 | 11 |
| Meta Ads | \$63.48 | \$47.24 | 7 | 10 |
| Pinterest Ads | \$85.30 | \$44.08 | 19 | 23 |
| TikTok Ads | \$78.75 | \$46.86 | not within the data | not within the data |

After two years TikTok's customers are still \$17.58 short of their CAC.

*These ratios use last-click credit. Brand search in particular may look better than it is, because it catches people who were already looking for Emberlane; notebook 4 tests how much demand Meta really creates.*

### Spend response and marginal CAC · [notebook 3](notebooks/03_spend_response.ipynb)

#### 3. Extra spend has bought customers at the average CAC; what raises CAC is time (Q28)

![Spend against new customers](reports/figures/q28_spend_vs_customers.png)

A spend-response model for each ad platform (controlling for season and for drift over time) finds **no diminishing returns within the budgets run so far**: 10% more spend has brought about 10% more customers on Google, Meta and TikTok. At the same spend, though, a customer costs more every year: about **10% more on Google, 7% on Meta and 14% on TikTok**.

#### 4. Google has room to grow; Meta is at its limit and TikTok is past it (Q28)

![Marginal CAC against spend](reports/figures/q28_marginal_cac.png)

The planning case assumes the most diminishing returns the data allows.

| Channel | Average CAC (last 12 months) | Next customer, planning case | 24-month margin per customer | Verdict |
|---|---|---|---|---|
| Google Ads | \$48.23 | \$64.16 | \$90.72 | Room to about 4x today's spend, though above \$17.7k a month (the most ever spent) it's untested |
| Meta Ads | \$68.53 | \$81.73 | \$80.48 | At its limit; at the current drift its average CAC reaches its margin in about 2.6 years |
| TikTok Ads | \$81.73 | \$90.36 | \$61.17 | Loses money at every spend level seen |

Partner channels are limited by supply rather than budget: pop-ups (\$22–34 per customer) by the number of events, affiliates (\$31–36) by the partner network, and influencers (\$39–72) by which creators are booked.

### Channel tests · [notebook 4](notebooks/04_channel_tests.ipynb)

#### 5. Pausing Meta prospecting cost about 6 customers a day, hidden by creator posts the same fortnight (Q29)

![The Meta pause](reports/figures/q29_meta_pause.png)

Meta prospecting was switched off from 11 to 24 August 2025. On the raw totals nothing happened, because two creators' discount codes went live that same fortnight. With creator-code customers left out and the season adjusted for, total new customers fell by about 6 a day while Meta-credited customers fell by about 9. **Meta prospecting really caused about 72% of the customers credited to it** (85% without the season adjustment). Two weeks is short, so the 95% range is wide (6–100%).

![Meta reported vs caused](reports/figures/q29_meta_reported_vs_caused.png)

Per customer it really caused, Meta prospecting costs **\$72–84**, against \$80 of 24-month margin: **roughly break-even**, not the 1.4:1 that last-click credit suggests.

#### 6. TikTok's customers came back less often, and cutting its budget was the right call (Q30)

![TikTok reported vs real](reports/figures/q30_tiktok_reported_vs_real.png)

TikTok's own report put a purchase at \$35; on Shopify a new customer cost \$75. First orders were similar to Meta's (\$92 against \$95), but **only 20% of TikTok customers ordered again within a year, against 36%** for Meta and Google.

![The TikTok cut](reports/figures/q30_tiktok_cut.png)

Against the same months a year earlier, the April 2026 cut saved about **\$3,800 a month** and cost about 46 TikTok-credited customers a month, worth at most \$2,800 in two-year margin. Total new customers didn't measurably fall. The budget that's left costs \$94 per customer.

### International · [notebook 5](notebooks/05_international.ipynb)

#### 7. International orders keep a third to two-thirds less margin, lost mostly to shipping and tax-inclusive prices (Q32)

![Margin bridge by country](reports/figures/q32_margin_bridge.png)

Canada, the UK and Australia are 13% of orders. Baskets are the same size, but abroad the 3PL charges about \$29 an order against \$13 at home while customers pay about \$6, so **every international order loses about \$15 more on shipping**. UK and Australian shelf prices include VAT/GST, which takes another \$15 and \$9 an order. Margin per order: **US \$52, Canada \$34, Australia \$25, UK \$15**, and the UK is falling with the pound.

![LTV:CAC by country](reports/figures/q32_ltv_cac_by_country.png)

International customers come back just as often (35–37% within a year), so the problem is unit economics, not demand. On 24-month margin the UK only just covers its acquisition cost (1.0:1) and Australia manages 1.4:1, against 1.8:1 for Canada and 2.8:1 for the US. Charging international shipping at cost would lift Canada to 2.7:1. *Ad spend isn't split by country, so CAC assumes each channel costs the same per customer everywhere.*

### LTV levers · [notebook 6](notebooks/06_ltv_levers.ipynb)

#### 8. Bundles are the cheapest way to raise LTV; emails, refills and a higher shipping threshold barely move it (Q33)

![Margin per order by items](reports/figures/q33_margin_by_items.png)

55% of orders hold a single item. Because the 3PL charges mostly per parcel, a second item adds \$28 of margin while fulfilment rises only \$2.50, and orders with a gift set already earn about \$20 more.

![LTV levers](reports/figures/q33_ltv_levers.png)

| Lever | What the data shows |
|---|---|
| Retention emails and texts | Credited with \$190k–220k a year of repeat margin on last click, but subscribers come back no more often than non-subscribers (35–36%), and texts launching in 2024 didn't lift the repeat rate. Needs a holdout to prove any value. |
| Free-shipping threshold \$75 → \$85 (Mar 2025) | Season-adjusted, customers paid \$1.24 more shipping but bought \$2.44 less, so margin per order fell \$0.35. |
| Refill reminders | Only 6.6% of diffuser buyers refill within a year, and under a fifth of customers buy a diffuser: a small pool. |
| Bundles | One in ten single-item orders becoming a two-item bundle at 10% off would add \$2.34 per customer, more than the other three combined. |

*Refill and bundle sizes use the same illustrative take-up (one in ten), so they show which lever has room, not a forecast.*

### Budget plan · [notebook 7](notebooks/07_budget_plan.ipynb)

#### 9. For 15% more customers at 2:1 or better: double Google, fill partner capacity, trim Meta, stop TikTok (Q31)

![Budget split](reports/figures/q31_budget_split.png)

The plan puts each dollar where the next customer the ads actually cause is cheapest. It uses each channel's spend response and yearly cost drift (notebook 3), the share of its customers it really causes (Meta 72%, TikTok about 15%, from notebook 4) and its 24-month value (notebook 2). Because CAC rises every year, **the same budget would bring about 3% fewer customers**. The cheapest route to +15% costs **about \$599,000 of channel spend (+23%) at 2.24:1**. Even with no growth, moving money out of TikTok and Meta would buy the same customers for about \$85,000 less.

![Growth vs LTV:CAC](reports/figures/q31_growth_vs_ltv_cac.png)

A 2:1 floor allows about 20% growth. CAC barely moves through the year, so spend should follow demand: **October–December brings 30% of new customers and should get 30% of the budget** (about \$177,000), with November the biggest month. *The plan leans on Google, which has never been tested for incrementality and would run above any monthly spend seen so far: ramp it in steps and run a geo holdout before Q4.*

---

## 5. Recommendations

1. **Budget on margin LTV:CAC and on caused customers, not on platform reports.** Meta's dashboard claims twice the customers its prospecting ads cause, and TikTok's put a purchase at \$35 when a new customer cost \$75. Judge each channel on 24-month contribution margin against spend, adjusted for what tests show it really causes.
2. **Make Google the growth channel, in steps.** It is the only ad channel whose next customer is still worth more than it costs. The plan doubles it, which means monthly spend above anything run so far, so raise it through the first half of the year and run a geo holdout before Q4 to check how many of its customers it really causes.
3. **Grow partners to the limit of supply.** Pop-ups (3.7:1), affiliates and influencers bring the cheapest customers. Book more events, widen the affiliate network, and pay creators on customers who come back.
4. **Trim Meta prospecting and cut retargeting first.** Per customer it really causes, prospecting only breaks even, and retargeting returns 0.6:1 on last click alone.
5. **Keep TikTok off.** Only 20% of its customers order again within a year (36% for Meta and Google), and more than halving its spend didn't reduce total new customers.
6. **Plan for rising costs.** CAC rises 7–14% a year at the same spend, so a flat budget shrinks the business by about 3%. Growth targets need budget increases to match.
7. **Follow demand through the year.** CAC barely changes by month, so give October–December 30% of the budget, with November the largest month.
8. **Fix international unit economics before spending there.** Price international shipping closer to the \$29 the 3PL charges, and set UK and Australian prices with VAT/GST and the weaker pound in mind. Canada can take a small test budget now.
9. **Raise LTV through the basket.** Bundles, gift sets and second-item offers are the cheapest lever; roll back the \$85 free-shipping threshold, and test emails and texts with a holdout before giving them credit.

### Limitations

- **Tests are short and few.** Meta's incrementality comes from one two-week pause (95% range 6–100%), and TikTok's from one cut. Google has never been tested; the plan assumes all its customers are caused by the ads.
- **The spend response is extrapolated.** It is fitted on monthly data within the budgets actually run. The plan's Google spend is above any month so far, which is why it caps each ad channel at double today's spend.
- **Country CAC is estimated.** Ad spend isn't split by country, so each country's customers carry their channel's average CAC.
- **Illustrative levers.** The refill and bundle sizes assume one in ten customers take the offer; they rank the levers, they don't forecast them.
- **Organic held flat.** The budget plan holds organic, direct and email customers at last year's level, although they grew 7%.
- **Synthetic dataset.** The figures demonstrate the method and its business use, not results for a real store.

---

## 6. How to run

**Requirements:** Python 3.10+

```bash
git clone https://github.com/Votien-Inc/emberlane-shopify-scaling-decisions.git
cd emberlane-shopify-scaling-decisions
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
jupyter lab
```

Run the notebooks in `notebooks/` in order. The notebooks use paths relative to `notebooks/`, so open them from inside the repository. Notebook 1 rebuilds `data/processed/` (or run `python src/build_tables.py` from the repository root).

### Repository structure

```
emberlane-shopify-scaling-decisions/
├── data/
│   ├── raw/            # 13 source exports (Shopify, ad platforms, GA4, 3PLs, FX, finance)
│   └── processed/      # Cleaned tables (created by the notebooks, not committed)
├── notebooks/
│   ├── 01_analysis_tables.ipynb
│   ├── 02_ltv_cac_and_payback.ipynb
│   ├── 03_spend_response.ipynb
│   ├── 04_channel_tests.ipynb
│   ├── 05_international.ipynb
│   ├── 06_ltv_levers.ipynb
│   └── 07_budget_plan.ipynb
├── src/
│   └── build_tables.py # Cleaning rules from the earlier projects, as code
├── docs/
│   ├── business_questions.md
│   └── data_dictionary.md
├── reports/
│   └── figures/        # Charts used in this README
├── requirements.txt
└── README.md
```

---

### Data disclaimer

This project uses a **synthetic dataset**. Emberlane Home Co., its customers and its transactions are not real and do not represent any actual business. All names, emails and phone numbers are made up. The data was built to behave like real platform exports, including their data-quality problems. Figures are in US dollars (USD).

---

I can do the same for your business: *bring your acquisition costs and customer lifetime value together, show which channels earn back their cost and how fast, test whether your budget changes really worked, and turn it into next year's marketing plan.*

Invite to work on [Upwork](https://www.upwork.com/freelancers/uv23o9) · Reach out on [LinkedIn](https://www.linkedin.com/in/vince-okumu23/) · Or send me an email at vinny.otieno23@gmail.com

**Vincent Okumu** · Data Analyst

*Open to freelance Python, marketing analytics and e-commerce analytics work.*
