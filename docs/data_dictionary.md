# Data dictionary

Columns are described as their source system exports them. Known quirks are noted only where a real export would document them. Data-quality problems found and fixed are documented in `notebooks/01_clean_and_model.ipynb` and logged to `data/processed/cleaning_log.csv`.

Store timezone: `America/New_York`. Store (reporting) currency: USD.

## shopify_customers_export.csv: one row per customer account

| Column | Description |
|---|---|
| Customer ID | Shopify customer ID (13 digits; increases with creation time). |
| First Name, Last Name | May be blank for email-only sign-ups. |
| Email | Login / contact email. |
| Accepts Email Marketing, Accepts SMS Marketing | Consent flags. |
| Phone | Optional. |
| Default Address City / Province Code / Country Code / Zip | Default address. Blank for sign-ups who never checked out. |
| Total Spent | Lifetime spend snapshot in shop currency (USD), net of refunds. |
| Total Orders | Lifetime order count snapshot. |
| Tags | Comma-separated: `newsletter`, `VIP`, `wholesale`, `popup-YYYY-MM`, `popup-signup`, `test`. |
| Note | Free text (wholesale account notes). |
| Created At | When the account was created. Newsletter sign-ups can create an account long before their first order. |

## shopify_orders_export.csv: one row per order

| Column | Description |
|---|---|
| Id | Shopify order ID (primary key; joins line items and refunds). |
| Name | Order number shown to customers, `#1001` upward. Joins the 3PL files. |
| Email | Email entered at checkout. |
| Customer ID | Customer account. Blank for guest checkouts. |
| Financial Status | `paid`, `partially_refunded`, `refunded`, `voided`, `pending`. |
| Fulfillment Status | `fulfilled`, `unfulfilled`. |
| Currency | Presentment currency: USD, CAD, GBP, AUD. All money columns are in this currency. |
| Subtotal | Sum of line price x quantity, before discount. |
| Shipping | Shipping charged to the customer. |
| Taxes | Sales tax / GST / HST (US, CA, added on top) or VAT/GST included in price (GB, AU). |
| Total | Amount charged = Subtotal - Discount Amount + Shipping (+ Taxes where tax is not included). |
| Discount Code, Discount Amount | Order-level discount. Codes: `WELCOME10`, `THANKYOU15`, `BFCMyy`, `SUMMER20yy`, `MOM15`, `POPUP10`, affiliate codes (`…12`), influencer codes (`…15`). |
| Shipping Method | Standard, Express, International, Local Pickup, POS, Freight. |
| Created at | Order timestamp. |
| Cancelled at, Cancel Reason | Set when the order was cancelled. |
| Payment Method | `shopify_payments`, `shop_pay`, `paypal`, `gift_card`, `pos_card`, `cash`, `manual`. |
| Refunded Amount | Total refunded on this order (order currency). |
| Source | `web`, `pos` (pop-up markets), `shopify_draft_order` (B2B/wholesale). |
| Landing Site | First page of the session, including any `utm_*` and click-ID (`gclid`, `fbclid`, `ttclid`, `epik`) parameters. |
| Referring Site | Referrer URL of that session. |
| Tags | `wholesale`, `test`, `popup`. |
| Location | Pop-up market name for POS orders. |
| Shipping Province, Shipping Country, Shipping Zip | Ship-to address. |

## shopify_order_line_items.csv: one row per order line

| Column | Description |
|---|---|
| Order ID | Joins orders.Id. |
| Line Item ID | Primary key. |
| Lineitem name | Product title, plus ` / Colour` for variants. |
| Lineitem sku | Joins products.SKU. |
| Lineitem quantity | Units. |
| Lineitem price | Unit price in the order currency. |
| Lineitem discount | Order discount allocated to the line. |
| Vendor | Always Emberlane Home Co. |

## shopify_products.csv: one row per SKU (with history rows)

| Column | Description |
|---|---|
| Handle, Title | Product identifiers. |
| SKU | `EMB-<CAT>-nnn`. |
| Product Category | Candles, Diffusers & Oils, Bedding, Bath & Towels, Kitchen & Dining, Home Decor, Gift Sets. |
| Price (USD) | Current USD list price (prices rose 6% on 2025-01-15). |
| Unit Cost (USD) | Landed cost per unit (COGS). |
| Weight (g) | Shipping weight. |
| Status | `active` / `archived`. Seasonal candles sell only from mid-September to December. |
| Created At, Updated At | Dates. |

## shopify_refunds.csv: one row per refund

| Column | Description |
|---|---|
| Refund ID | Primary key. |
| Order ID | Joins orders.Id. |
| Refunded At | Timestamp. |
| Amount | Amount refunded (order currency). |
| Reason | Free-text reason. |
| Restocked | Whether items went back into stock. |

## meta_ads_campaign_daily.csv: Meta Ads Manager, campaign x day

`Reporting starts`, `Reporting ends`, `Campaign name`, `Amount spent (USD)`, `Impressions`, `Link clicks`, `Purchases`, `Purchases conversion value`.

Campaign naming: `PROS_*` = prospecting (new-customer acquisition), `RT_*` = retargeting. Purchases are Meta-attributed: 7-day click and 1-day view, all customers.

## google_ads_campaign_report.csv: Google Ads campaign report

The standard UI download has a title block above the header and total rows at the bottom.
Columns: `Day`, `Campaign`, `Campaign type` (Search, Shopping, Performance Max), `Currency code`, `Cost`, `Impr.`, `Clicks`, `Conversions` (data-driven attribution, fractional), `Conv. value`.
`Search | Brand` captures people already searching for the brand name.

## tiktok_ads_daily.csv: TikTok Ads Manager, campaign x day

`stat_time_day`, `campaign_name`, `spend` (USD), `impressions`, `clicks`, `conversions`, `total_purchase_value`. Starts 2024-03-04.

## other_marketing_costs.csv: finance sheet of off-platform marketing costs

| Column | Description |
|---|---|
| month | Month incurred. |
| category | Influencer, Affiliate, Events, Paid Social (Pinterest test), Software, Creative, SEO / Content. |
| description | Invoice line. Influencer rows name the creator. |
| amount_usd | Cost in USD. |
| notes | Influencer discount code, event date, and similar. |

## ga4_traffic_acquisition_daily.csv: GA4 Traffic acquisition report, by day

`Date`, `Session source / medium`, `Sessions`, `Total users`, `New users`, `Engaged sessions`, `Add to carts`, `Checkouts`, `Ecommerce purchases`, `Purchase revenue` (USD). Excludes POS and wholesale.

## 3pl_fulfillright_invoices_2022_2024.csv: 3PL #1, shipments until 31 May 2024

`Order #` (= orders.Name), `Ship Date` (MM/DD/YYYY), `Carrier`, `Service`, `Weight (oz)`, `Pick Fee`, `Pack Materials`, `Postage`, `Total` (USD).

## 3pl_parcelwise_invoices_2024_2026.csv: 3PL #2, shipments from 1 June 2024

`client_order_ref` (`EMB-` + order number), `shipped_at` (UTC), `carrier_service`, `billable_weight_lb`, `fulfillment_fee`, `postage_cost`, `surcharges` (peak, residential), `total_cost_usd`, `is_reship`.

## fx_rates_monthly.csv

`month` (YYYY-MM), `currency` (CAD, GBP, AUD), `usd_per_unit`. Multiply a local amount by the rate to get USD.

## Useful business facts

- Shopify Payments fees: 2.9% + $0.30 per online order (2.7% for POS). These fees are not in any file, so apply them if you model contribution margin.
- Free US shipping threshold: $75 until 2025-02-28, then $85. The standard shipping fee was $6.95, then $7.95.
- Store launch: 2022-12-01, so every customer's first order is inside the data. There is no left-censoring.
- Data cut-off: 2026-11-30. Recent cohorts are right-censored.

---

# Processed tables

Created in `data/processed/` by `src/build_tables.py` (run from notebook 1) unless stated. Money is in USD without sales tax, converted at the order month's average rate.

## fact_orders: one row per order

Test orders are removed; wholesale and cancelled orders are kept and flagged.

| Column | Meaning |
|---|---|
| order_id, order_number | Shopify order ID and order number (without `#`). |
| order_ts, order_date, order_month | Order time (store-local), date and YYYY-MM. |
| customer_key | The person after duplicate accounts are merged: the oldest Customer ID in the group, or `guest:` + email for buyers with no account. |
| customer_order_seq, is_first_order | Position among the person's valid orders (1 = first); blank for orders that are not valid. |
| country, currency, fx_rate | Shipping country, order currency and the USD rate used. |
| gross_sales_usd, discount_usd, net_sales_usd | Goods value before discount, discount, and goods value after discount. UK and Australian VAT/GST is removed. |
| refund_usd | Refunds on the ex-tax, ex-shipping basis, capped at net sales; 0 on cancelled orders. |
| net_revenue_usd | Net sales minus refunds; 0 for cancelled orders. |
| shipping_revenue_usd | Shipping charged to the customer; 0 for cancelled orders. |
| cogs_usd | Product cost at the unit cost in force on the order date; 0 for cancelled orders. |
| fulfillment_cost_usd | 3PL pick, pack, packaging, postage and surcharges, including reships. |
| payment_fee_usd | Shopify Payments fee: 2.9% + $0.30 of the total charged online, 2.7% at POS, 0 if voided. |
| contribution_margin_usd | net_revenue + shipping_revenue − cogs − fulfillment_cost − payment_fee. |
| units | Items in the order. |
| financial_status, is_cancelled, is_wholesale, in_scope, is_valid | Status flags. **Valid** = in scope (not wholesale) and not cancelled. |
| source, pos_location | `web`, `pos` or `shopify_draft_order`; the pop-up event for POS sales. |
| discount_code, discount_type | Code used (upper-case) and its type: None, Welcome, Loyalty, Black Friday, Seasonal sale, Pop-up, Influencer, Affiliate. |
| attribution_rule, channel, channel_group, campaign, campaign_type | Last-click channel of the order and the rule that set it (1 POS, 2 UTM, 3 click ID, 4 referrer, 5 Direct), as in the CAC project. |
| utm_campaign | The order's UTM campaign tag (lower-case), used to match ad-platform campaigns. |

## fact_order_lines: one row per order line

| Column | Meaning |
|---|---|
| order_line_id, order_id | Line and order IDs. |
| sku, product_title, category | Product, after SKU repairs. |
| qty | Quantity. |
| line_gross_usd, line_discount_usd, line_net_usd | Line value before discount, discount, and after discount (ex-tax). |
| unit_cost_usd, line_cogs_usd | Unit cost in force on the order date, and qty × unit cost. |
| order_date, customer_key, is_first_order, is_valid | Copied from the order. |

## dim_customers: one row per new customer

One row per person with at least one valid order, described by their first valid order.

| Column | Meaning |
|---|---|
| customer_key | As in fact_orders. |
| first_order_id, first_order_date | The first valid order. |
| cohort_month | YYYY-MM of the first order: the customer's monthly cohort. |
| first_order_country | Shipping country of the first order. |
| acquisition_channel, acquisition_channel_group, acquisition_campaign, acquisition_campaign_type | Channel, group, campaign and campaign type of the first order. |
| first_discount_code, first_discount_type | Discount code and type on the first order. |
| first_order_net_revenue_usd, first_order_margin_usd, first_order_units | Value of the first order. |
| first_product_sku, first_product, first_product_category | The highest-value line of the first order. |
| n_accounts | Shopify accounts merged into this person (0 for guest-only buyers). |
| accepts_email, accepts_sms | Marketing consent on any of their accounts. |
| is_guest_only | True if the person never created an account. |

## spend_daily: one row per ad platform, campaign and day

Google Ads, Meta Ads and TikTok Ads. Pinterest has no daily export and appears only in `spend_monthly`.

| Column | Description |
|---|---|
| date, month | Day and `YYYY-MM` month. |
| channel | Google Ads, Meta Ads, TikTok Ads (same names as `fact_orders.channel`). |
| campaign_key | Campaign name in the format of `fact_orders.utm_campaign`. Meta's relaunched `PROS_ADV+_Shopping_v2` maps to `pros_advantage+_shopping`, the tag its ads kept. |
| campaign_type | Same values as `fact_orders.campaign_type`. |
| spend_usd, impressions, clicks | As reported by the platform. |
| platform_conversions, platform_conversion_value_usd | Purchases the platform credits to itself, by its own attribution rules (Google: data-driven, fractional; Meta: 7-day click and 1-day view). New and returning customers alike. |

## spend_monthly: one row per month, channel, campaign type and cost type

Every marketing cost: the three ad platforms plus the finance sheet.

| Column | Description |
|---|---|
| month | `YYYY-MM`. |
| channel | Ad platforms and partner channels use the `fact_orders.channel` names. Support costs use Creative production, SEO agency, Email & SMS platform. |
| channel_group | Paid ads, Partners, Support. |
| cost_type | Media (ad spend), Partner fees (influencers, affiliates, pop-up booths), Support costs (creative, SEO, email and SMS platform). |
| campaign_type | As in `spend_daily`; Prospecting for Pinterest; blank for other costs. |
| source | Google report, Meta report, TikTok report or Finance sheet. |
| spend_usd | Cost in USD. Can be negative where a credit note exceeds the month's fees. |
| impressions, clicks, platform_conversions, platform_conversion_value_usd | Summed from `spend_daily`; blank for finance-sheet costs. |

## cleaning_log

One row per cleaning step, orders and spend together: the table, what was done, and how many rows it touched.

## channel_month: one row per acquisition channel and month (notebook 1)

| Column | Meaning |
|---|---|
| month, channel, channel_group | Month (`YYYY-MM`) and acquisition channel, as in `dim_customers`. |
| spend_usd | Spend traceable to the channel: ad media for Google, Meta, TikTok and Pinterest; partner fees for influencers, affiliates and pop-up events. 0 for organic and owned channels. Support costs are not included (see `spend_monthly`). |
| new_customers | New customers whose first order that month is credited to the channel. |
| cac_usd | spend_usd ÷ new_customers; blank when there is no spend or no new customer. |
| margin_ltv_{N}m_sum | Contribution margin from these customers' orders in their first N months (3, 6, 12, 24), first order included, summed over the customers observed for N months. |
| customers_{N}m_observed | Customers whose first order is at least N months before the cut-off. Average LTV = margin_ltv_{N}m_sum ÷ customers_{N}m_observed, for any grouping of rows. |

## ltv_cac_by_channel (notebook 2)

One row per paid or partner channel and horizon, plus a blended row. Influencers are credited with customers who used their link or their discount code.

| Column | Meaning |
|---|---|
| channel, horizon_months | Credited channel; 12 or 24 months. Cohorts: first orders up to Nov 2025 (12 months) or Nov 2024 (24 months). |
| new_customers, spend_usd | New customers and channel spend (media or partner fees) over those cohort months. The blended row counts all spend, support costs included. |
| ltv | Average contribution margin per customer over the horizon, first order included. |
| cac, cac_fully_loaded | spend_usd ÷ new_customers; fully loaded adds support costs per new customer over the same months. |
| ltv_cac, ltv_cac_fully_loaded | ltv ÷ cac and ltv ÷ cac_fully_loaded. |

## ltv_cac_by_campaign_type (notebook 2)

Google and Meta campaign types, 12-month horizon. Untagged Google customers are shared across that month's tagged Google campaign types. Columns: channel, campaign_type, new_customers, spend_usd, ltv_12m, cac, ltv_cac_12m.

## ltv_cac_by_cohort (notebook 2)

12-month LTV:CAC by quarter of first order: blended (all spend) and Google, Meta and TikTok.

## payback_by_channel (notebook 2)

| Column | Meaning |
|---|---|
| channel | Paid or partner channel. |
| cac | Channel spend ÷ credited new customers, all months. |
| first_order_margin | Average contribution margin of the first order. |
| payback_month, payback_month_fully_loaded | First month (0 = first order alone) in which cumulative margin per customer covers CAC (or CAC plus support costs per new customer). Blank if not reached. |
| margin_24m | Average cumulative margin after 24 months. |
| longest_observed_month | Longest horizon with at least 100 observed customers. |

## cumulative_margin_by_channel (notebook 2)

Average cumulative contribution margin per customer by month since the first order (0 to 36), one column per paid or partner channel. Each month uses only customers observed for that long.

## spend_response_fit (notebook 3)

One row per ad platform (Google, Meta, TikTok). Model: log(new customers) = a + b·log(media spend) + c·log(Direct + Organic search new customers) + g·years, fitted on monthly data.

| Column | Meaning |
|---|---|
| channel, months | Ad platform and the number of months with both spend and customers. |
| elasticity, ci_low, ci_high | b and its 95% confidence interval. 1 = constant returns; below 1 = diminishing returns. |
| elasticity_yoy | b from the year-on-year check (each month against the same month a year earlier). |
| cac_drift_per_year | Change in CAC over a year at the same spend, from g. |
| r_squared | Share of the variation in log customers the model explains. |

## marginal_cac_headroom (notebook 3)

| Column | Meaning |
|---|---|
| monthly_spend_now, cac_now | Average monthly media spend and average CAC, December 2025 to November 2026. |
| planning_elasticity | Lower end of the elasticity's 95% interval, capped at 1. |
| marginal_cac_now | Cost of the next customer at today's spend in the planning case: cac_now ÷ planning_elasticity. |
| ltv_24m | 24-month contribution margin per customer (ltv_cac_by_channel). |
| spend_ceiling_x_now, monthly_spend_ceiling | Spend at which the planning-case marginal CAC reaches ltv_24m, as a multiple of today's spend and in dollars a month. Blank if the marginal CAC is above ltv_24m even at the lowest spend ever run. |
| max_monthly_spend_seen | Highest monthly media spend in the data. |
| years_until_cac_reaches_ltv | Years until cac_now, rising at cac_drift_per_year, reaches ltv_24m. 0 if it already has. |

## meta_pause_test (notebook 4)

The Meta prospecting pause (11-24 August 2025) against a baseline of 21 July - 10 August and 25 August - 21 September.

| Column | Meaning |
|---|---|
| series | Meta-credited new customers, all new customers except creator-code users, Organic social, Direct. |
| baseline_per_day | Average new customers a day in the baseline weeks. |
| season_factor | Pause-window average ÷ baseline average for the same calendar dates in 2023 and 2024 (averaged). |
| expected_per_day, actual_per_day, change_per_day | Baseline × season factor; the actual average during the pause; their difference. |

## meta_reported_vs_caused (notebook 4)

Meta prospecting in the baseline weeks: purchases a day reported by Meta, new customers a day credited by Shopify (last click), and customers a day caused (credited × incrementality from the pause), each with spend ÷ customers as cost_per_customer.

## tiktok_vs_paid_channels (notebook 4)

TikTok, Meta and Google. First-order value and margin, share using the welcome code, share ordering again within 12 months and orders in 12 months (customers acquired at least a year before the cut-off); platform-reported cost per purchase (all time); Shopify CAC, 24-month margin and LTV:CAC from ltv_cac_by_channel.

## tiktok_cut_test (notebook 4)

TikTok spend, TikTok-credited new customers and all new customers per day, and TikTok CAC, for the four months before and after the 1 April 2026 cut and the same months a year earlier.

## international_per_order (notebook 5)

One row per shipping country (US, CA, GB, AU), averages per valid order in USD.

| Column | Meaning |
|---|---|
| orders, units | Valid orders and average units per order. |
| net_revenue, shipping_charged, product_cost, fulfilment, payment_fees, contribution_margin, margin_pct | Average per order; margin_pct = contribution margin ÷ (net revenue + shipping charged). |
| us_margin | US contribution margin per order, the start of the bridge (blank for the US). |
| tax_included_in_price | VAT (UK, 20%) or GST (Australia, 10%) collected inside the shelf price: net revenue × rate. |
| currency_and_local_prices | US net revenue − (country net revenue + tax_included_in_price). |
| shipping_cost_not_recovered | (fulfilment − shipping charged) minus the same gap in the US. |
| other | Remainder, mainly payment fees. |

## international_ltv_cac (notebook 5)

One row per country of the first order; customers acquired December 2022 - November 2024.

| Column | Meaning |
|---|---|
| customers, paid_share, came_back_12m | New customers, share credited to a paid or partner channel, share ordering again within 12 months. |
| ltv_24m | Average 24-month contribution margin per customer. |
| cac | Average of each customer's credited-channel 24-month CAC (ltv_cac_by_channel); organic and owned channels count as zero. |
| ltv_cac | ltv_24m ÷ cac. |
| orders_per_customer_24m | Orders per customer in the 24-month window (international only). |
| ltv_shipping_at_cost, ratio_shipping_at_cost | LTV and LTV:CAC if every order carried shipping_cost_not_recovered. |
| ltv_shipping_and_ex_tax_price, ratio_shipping_and_ex_tax_price | As above, plus prices raised by the tax rate in the UK and Australia. |
| ratio_24m_now | ltv_24m ÷ cac. |

## ltv_levers (notebook 6)

One row per lever for raising LTV.

| Column | Meaning |
|---|---|
| lever | Retention emails and texts, higher free-shipping threshold, refill reminders, bundles. |
| evidence | Measured in the data, or illustrative (one in ten take-up). |
| extra_margin_per_customer_24m | Extra 24-month contribution margin per customer. Emails: repeat-order margin in the first 12 months, subscribers minus non-subscribers. Threshold: season-adjusted change in margin per order × 24-month orders per customer. Refills: 10% of diffuser buyers who haven't refilled add a refill to an order. Bundles: 10% of single-item orders gain a second item at 10% off. |
| running_cost | What the lever costs to run. |
| share_of_ltv | extra_margin_per_customer_24m ÷ the 24-month baseline LTV. |

## free_shipping_threshold_test (notebook 6)

US web orders before and after the free-shipping threshold rose from \$75 to \$85 on 1 March 2025, with the same months of 2024 for the season.

| Column | Meaning |
|---|---|
| period | Jan-Feb or Mar-Jun, 2024 or 2025. |
| orders_per_day, free_shipping_share | Orders a day; share with no shipping charge. |
| share_just_below, share_just_above | Share of orders with net sales within \$10 below / above the threshold in force (2024 rows use the same dollar bands). |
| net_sales, shipping_charged, contribution_margin | Averages per order, USD. |

## budget_plan_2027 (notebook 7)

One row per paid or partner channel plus a total: the cheapest split for 15% more new customers.

| Column | Meaning |
|---|---|
| spend_last_12m, spend_plan, change | Annual channel spend (media and partner fees), December 2025 - November 2026 and planned; change = plan ÷ last − 1. |
| credited_last_12m, credited_plan | New customers credited to the channel (influencer link or code). Plan: last 12 months × (spend ratio)^planning elasticity ÷ (1 + yearly CAC drift); partners at constant CAC. |
| caused_change | (credited_plan − credited_last_12m) × incrementality (Google 100%, Meta 72%, TikTok about 15%, partners 100%). |

## budget_growth_frontier (notebook 7)

One row per growth target from 0% to 30%.

| Column | Meaning |
|---|---|
| growth_target, reached | Growth in new customers vs the last 12 months, and whether the plan reaches it. |
| budget, new_customers | Channel spend and new customers of the cheapest plan reaching it. |
| ltv_cac | Blended 24-month LTV:CAC: 24-month margin of all new customers ÷ channel spend. |
| marginal_cost_per_caused_customer | What the last caused customer costs in that plan. |

## budget_phasing_2027 (notebook 7)

One row per month of 2027.

| Column | Meaning |
|---|---|
| share_of_customers | Share of new customers arriving in that calendar month, December 2023 - November 2026. |
| google_meta_cac | Google and Meta spend ÷ their credited new customers in that calendar month, same period. |
| plan_spend | share_of_customers × the planned channel budget. |

