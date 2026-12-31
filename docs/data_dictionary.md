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

Created in `data/processed/` by the notebooks (notebook 1 unless stated). Money is in USD without sales tax, converted at the order month's average rate.

*Added as the notebooks are built.*
