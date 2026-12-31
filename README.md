<h1 align="center">Emberlane Home Co.: Scaling Decisions</h1>

<p align="center">
<b>Where should a direct-to-consumer home-goods brand on Shopify put its next marketing dollar, and how fast can it grow without losing money? <i>(Work in progress: the headline result goes here once the analysis is done.)</i></b>
</p>

<p align="center">
<code>Python</code> · <code>pandas</code> · <code>Matplotlib</code> · <code>SciPy</code> · <code>Jupyter</code> · <code>LTV:CAC</code> · <code>Payback</code> · <code>Incrementality</code> · <code>Budget allocation</code>
</p>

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

*Notebook 1 is done; notebooks 2–7 are planned.*

| Notebook | What it does | Questions |
|---|---|---|
| [`01_analysis_tables`](notebooks/01_analysis_tables.ipynb) | Build the cleaned tables, check they match the earlier projects, and put each channel's spend, new customers and contribution-margin LTV side by side, month by month | Foundation |
| `02_ltv_cac_and_payback` | LTV:CAC by channel and cohort, and months to earn back acquisition cost | Q26, Q27 |
| `03_spend_response` | Spend-response curves and marginal CAC by channel | Q28 |
| `04_channel_tests` | The August 2025 Meta prospecting pause and the TikTok budget cut, judged on customers and lifetime value | Q29, Q30 |
| `05_international` | Margin, LTV and CAC for Canada, the UK and Australia against the US | Q32 |
| `06_ltv_levers` | What retention messaging, refill products, bundles and the free-shipping threshold are worth | Q33 |
| `07_budget_plan` | Next year's channel budget for a growth target at a target LTV:CAC | Q31 |

---

## 4. Results

*To come.*

---

## 5. Recommendations

*To come.*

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
│   └── 01_analysis_tables.ipynb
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
