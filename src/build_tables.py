"""Build the cleaned analysis tables from the raw exports in data/raw.

The cleaning rules are the same as in the earlier projects in this series, where each one is explained step by step:

* Orders, customers, products, refunds, fulfilment, attribution and contribution margin:
  emberlane-shopify-ltv-analysis, notebooks/01_clean_and_model.ipynb
  (which extends emberlane-shopify-cac-analysis, notebooks/01_clean_and_model.ipynb)
* Marketing spend (Google, Meta, TikTok and the finance sheet):
  emberlane-shopify-cac-analysis, notebooks/02_marketing_spend.ipynb

Here they are code only. Run `build()` (notebook 1 does) or `python src/build_tables.py` from the repository root.
"""
from pathlib import Path
from urllib.parse import urlparse, parse_qs

import numpy as np
import pandas as pd

STORE_TZ = "America/New_York"
DATA_START, DATA_END = "2022-12-01", "2026-11-30"

FILES = {
    "orders": "shopify_orders_export.csv",
    "lines": "shopify_order_line_items.csv",
    "customers": "shopify_customers_export.csv",
    "products": "shopify_products.csv",
    "refunds": "shopify_refunds.csv",
    "fx": "fx_rates_monthly.csv",
    "fulfillright": "3pl_fulfillright_invoices_2022_2024.csv",
    "parcelwise": "3pl_parcelwise_invoices_2024_2026.csv",
    "other_costs": "other_marketing_costs.csv",
    "meta": "meta_ads_campaign_daily.csv",
    "tiktok": "tiktok_ads_daily.csv",
}


class CleaningLog(list):
    def add(self, table, step, rows):
        self.append({"table": table, "step": step, "rows_affected": int(rows)})


# ---------------------------------------------------------------- parsing helpers

TS_PATTERNS = {
    "shopify_offset": r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [+-]\d{4}$",
    "iso_utc": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$",
    "us_local": r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$",
}


def ts_format_counts(s):
    s = s.str.strip()
    return {name: int(s.str.match(p).sum()) for name, p in TS_PATTERNS.items()}


def parse_ts(s, tz=STORE_TZ):
    """Mixed-format timestamps -> naive store-local datetimes. Fails loudly on anything unrecognised."""
    s = s.str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    m = s.str.match(TS_PATTERNS["shopify_offset"])
    out[m] = pd.to_datetime(s[m], format="%Y-%m-%d %H:%M:%S %z", utc=True).dt.tz_convert(tz).dt.tz_localize(None)
    m = s.str.match(TS_PATTERNS["iso_utc"])
    out[m] = pd.to_datetime(s[m], format="%Y-%m-%dT%H:%M:%SZ", utc=True).dt.tz_convert(tz).dt.tz_localize(None)
    m = s.str.match(TS_PATTERNS["us_local"])
    out[m] = pd.to_datetime(s[m], format="%m/%d/%Y %H:%M")
    unparsed = (s != "") & out.isna()
    assert not unparsed.any(), f"Unrecognised timestamps: {s[unparsed].head().tolist()}"
    return out


def is_text_money(s):
    return s.str.contains(r"[^0-9.\-]", regex=True) & (s != "")


def parse_money(s):
    """'$1,284.00' / 'CA$112.00' / '' -> float (blank -> 0)."""
    return pd.to_numeric(s.str.replace(r"[^0-9.\-]", "", regex=True).replace("", "0"))


def to_num(s):
    """Platform exports: '1,284.00' / '--' / '' -> float ('--' and blank -> 0)."""
    return pd.to_numeric(s.str.replace(",", "", regex=False).replace({"": "0", "--": "0"}))


def norm_email(s):
    return s.str.strip().str.lower().str.replace(r"\+[^@]*@", "@", regex=True)


# ---------------------------------------------------------------- orders and customers

def clean_orders(raw, log):
    o = raw["orders"].copy()
    hdr = o["Id"] == "Id"
    o = o[~hdr]
    log.add("orders", "drop repeated header rows", hdr.sum())
    dup = o.duplicated()
    o = o[~dup].copy()
    log.add("orders", "drop exact duplicate rows", dup.sum())
    assert o["Id"].is_unique

    money = ["Subtotal", "Shipping", "Taxes", "Total", "Discount Amount", "Refunded Amount"]
    log.add("orders", "parse money stored as text", pd.concat([is_text_money(o[c]) for c in money], axis=1).any(axis=1).sum())
    log.add("orders", "blank Discount Amount set to 0", (o["Discount Amount"] == "").sum())
    for c in money:
        o[c] = parse_money(o[c])

    status_raw = o["Financial Status"]
    o["financial_status"] = status_raw.str.strip().str.lower().str.replace(" ", "_")
    log.add("orders", "standardise Financial Status spelling", (status_raw != o["financial_status"]).sum())
    log.add("orders", "timestamps in UTC 'Z' format converted to store-local", ts_format_counts(o["Created at"])["iso_utc"])
    o["order_ts"] = parse_ts(o["Created at"])
    o["cancelled_ts"] = parse_ts(o["Cancelled at"])
    o["email_norm"] = norm_email(o["Email"])
    o["is_test"] = o["Tags"].str.contains("test")
    o["is_wholesale"] = o["Tags"].str.contains("wholesale") | (o["Source"] == "shopify_draft_order")
    o["is_cancelled"] = o["cancelled_ts"].notna()
    return o


def clean_customers(raw, log):
    c = raw["customers"].copy()
    dup = c.duplicated()
    c = c[~dup].copy()
    log.add("customers", "drop exact duplicate rows", dup.sum())
    assert c["Customer ID"].is_unique

    country = {"US": "US", "USA": "US", "UNITED STATES": "US", "U.S.": "US", "CA": "CA", "CAN": "CA", "CANADA": "CA",
               "GB": "GB", "UK": "GB", "UNITED KINGDOM": "GB", "AU": "AU", "AUS": "AU", "AUSTRALIA": "AU", "": ""}
    cc_raw = c["Default Address Country Code"]
    c["country"] = cc_raw.str.strip().str.upper().map(country)
    assert c["country"].notna().all()
    log.add("customers", "country names / 3-letter codes -> ISO-2", (cc_raw != c["country"]).sum())

    zip_raw = c["Default Address Zip"].str.strip()
    us4 = (c["country"] == "US") & zip_raw.str.fullmatch(r"\d{4}")
    c["zip"] = np.where(us4, zip_raw.str.zfill(5), zip_raw)
    log.add("customers", "restore leading zero on 4-digit US ZIPs", us4.sum())

    flags = {"yes": True, "true": True, "1": True, "y": True, "no": False, "false": False, "0": False, "n": False}
    c["accepts_email"] = c["Accepts Email Marketing"].str.strip().str.lower().map(flags)
    c["accepts_sms"] = c["Accepts SMS Marketing"].str.strip().str.lower().map(flags)
    assert c[["accepts_email", "accepts_sms"]].notna().all().all()
    log.add("customers", "standardise yes/no flags", (~c["Accepts Email Marketing"].isin(["yes", "no"])).sum())

    fixed = 0
    for col, new in [("First Name", "first_name"), ("Last Name", "last_name")]:
        s = c[col].str.strip()
        bad = (s != "") & ((s == s.str.upper()) | (s == s.str.lower()))
        c[new] = np.where(bad, s.str.title(), s)
        fixed += bad.sum()
    log.add("customers", "fix ALL CAPS / lower-case names", fixed)

    c["created_ts"] = parse_ts(c["Created At"])
    c["email_norm"] = norm_email(c["Email"])
    c["is_test"] = c["Tags"].str.contains("test")
    return c.sort_values("Customer ID")


def resolve_identities(o, c, log):
    """Union-find: link account IDs sharing an email (rule 1) or local part + name + ZIP (rule 2); key every order."""
    parent = {cid: cid for cid in c["Customer ID"]}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union_groups(df, keys):
        links = 0
        for _, ids in df.groupby(keys)["Customer ID"]:
            ids = ids.tolist()
            for other in ids[1:]:
                a, b = find(ids[0]), find(other)
                if a != b:
                    parent[max(a, b)] = min(a, b)
                    links += 1
        return links

    rule1 = union_groups(c[c["email_norm"] != ""], ["email_norm"])
    c["email_local"] = c["email_norm"].str.split("@").str[0]
    named = c[(c["first_name"] != "") & (c["zip"] != "")].assign(fn=lambda d: d["first_name"].str.lower(),
                                                                  ln=lambda d: d["last_name"].str.lower())
    rule2 = union_groups(named, ["email_local", "fn", "ln", "zip"])
    c["customer_key"] = c["Customer ID"].map(find)
    log.add("customers", "accounts merged: same normalised email (rule 1)", rule1)
    log.add("customers", "accounts merged: same local part + name + ZIP (rule 2)", rule2)

    id_to_key = dict(zip(c["Customer ID"], c["customer_key"]))
    email_to_key = c[c["email_norm"] != ""].drop_duplicates("email_norm").set_index("email_norm")["customer_key"].to_dict()
    o["customer_key"] = o["Customer ID"].map(id_to_key)
    guest = o["customer_key"].isna()
    o.loc[guest, "customer_key"] = o.loc[guest, "email_norm"].map(email_to_key)
    unmatched = o["customer_key"].isna()
    o.loc[unmatched, "customer_key"] = "guest:" + o.loc[unmatched, "email_norm"]
    log.add("orders", "guest checkouts linked to a customer account by email", (guest & ~unmatched).sum())
    log.add("orders", "guest checkouts with no account (keyed on email)", unmatched.sum())

    all_order_ids = set(o["Id"])
    o["is_test"] |= o["email_norm"].isin(set(c.loc[c["is_test"], "email_norm"]))
    log.add("orders", "test orders removed (tag 'test' or test-account email)", o["is_test"].sum())
    test_order_ids = set(o.loc[o["is_test"], "Id"])
    o = o[~o["is_test"]].copy()
    o["in_scope"] = ~o["is_wholesale"]
    return o, c, all_order_ids, test_order_ids


def convert_currency(o, raw, log):
    fx = raw["fx"].copy()
    fx["usd_per_unit"] = fx["usd_per_unit"].astype(float)
    months = pd.period_range(DATA_START, DATA_END, freq="M").astype(str)
    fx_wide = fx.pivot(index="month", columns="currency", values="usd_per_unit").reindex(months)
    log.add("fx", "missing month/currency rates forward-filled", fx_wide.isna().sum().sum())
    fx_wide = fx_wide.ffill().bfill()
    fx_wide["USD"] = 1.0
    fx_long = fx_wide.rename_axis("month").reset_index().melt(id_vars="month", var_name="currency", value_name="fx_rate")

    o["order_month"] = o["order_ts"].dt.to_period("M").astype(str)
    o = o.merge(fx_long, left_on=["order_month", "Currency"], right_on=["month", "currency"], how="left").drop(columns=["month", "currency"])
    assert o["fx_rate"].notna().all()

    # UK and Australian prices include VAT/GST: strip it so every market is ex-tax
    net_incl = o["Subtotal"] - o["Discount Amount"]
    tax_included = o["Shipping Country"].isin(["GB", "AU"])
    o["ex_tax_factor"] = np.where(tax_included & (net_incl > 0), (net_incl - o["Taxes"]) / net_incl.where(net_incl > 0, 1), 1.0)
    o["gross_sales_usd"] = (o["Subtotal"] * o["ex_tax_factor"] * o["fx_rate"]).round(2)
    o["discount_usd"] = (o["Discount Amount"] * o["ex_tax_factor"] * o["fx_rate"]).round(2)
    o["net_sales_usd"] = o["gross_sales_usd"] - o["discount_usd"]
    o["shipping_revenue_usd"] = (o["Shipping"] * o["fx_rate"]).round(2)
    o["total_charged_usd"] = (o["Total"] * o["fx_rate"]).round(2)
    return o


def clean_products(raw, log):
    p = raw["products"].copy()
    categories = ["Candles", "Diffusers & Oils", "Bedding", "Bath & Towels", "Kitchen & Dining", "Home Decor", "Gift Sets"]
    canon = {k.lower(): k for k in categories}
    cat_raw = p["Product Category"]
    p["category"] = cat_raw.str.strip().str.lower().str.replace(" and ", " & ").map(canon)
    assert p["category"].notna().all()
    log.add("products", "standardise category spelling", (cat_raw != p["category"]).sum())

    p["price_usd"] = p["Price (USD)"].astype(float)
    p["unit_cost_usd"] = pd.to_numeric(p["Unit Cost (USD)"].replace("", np.nan))
    p["updated_at"] = pd.to_datetime(p["Updated At"])
    missing = p["unit_cost_usd"].isna()
    cat_ratio = (p["unit_cost_usd"] / p["price_usd"]).groupby(p["category"]).median()
    p.loc[missing, "unit_cost_usd"] = (p.loc[missing, "price_usd"] * p.loc[missing, "category"].map(cat_ratio)).round(2)
    log.add("products", "impute missing unit cost from category cost ratio", missing.sum())

    p = p.sort_values(["SKU", "updated_at"])
    log.add("products", "SKUs with an older cost row (effective-dated)", p["SKU"].duplicated().sum())
    first_row = ~p["SKU"].duplicated()
    p["valid_from"] = pd.to_datetime(np.where(first_row, pd.Timestamp("2000-01-01"), p["updated_at"])).astype("datetime64[ns]")
    cost_history = p[["SKU", "valid_from", "unit_cost_usd"]].rename(columns={"SKU": "sku"})
    dim_product = (p.drop_duplicates("SKU", keep="last")
                   .rename(columns={"SKU": "sku", "Title": "product_title"})[["sku", "product_title", "category", "price_usd"]])
    return dim_product, cost_history


def clean_lines(raw, o, dim_product, cost_history, all_order_ids, test_order_ids, log):
    li = raw["lines"].copy()
    dup = li.duplicated()
    li = li[~dup].copy()
    log.add("lines", "drop exact duplicate rows", dup.sum())

    sku_raw = li["Lineitem sku"]
    li["sku"] = sku_raw.str.strip().str.upper().str.replace("_", "-")
    log.add("lines", "repair SKU formatting (case / spaces / underscore)", ((sku_raw != li["sku"]) & (sku_raw != "")).sum())
    blank = li["sku"] == ""
    title_to_sku = dict(zip(dim_product["product_title"], dim_product["sku"]))
    li.loc[blank, "sku"] = li.loc[blank, "Lineitem name"].str.split(" / ").str[0].map(title_to_sku)
    assert li["sku"].notna().all() and li["sku"].isin(dim_product["sku"]).all()
    log.add("lines", "recover blank SKU from product title", blank.sum())

    orphan = ~li["Order ID"].isin(all_order_ids)
    li = li[~orphan & ~li["Order ID"].isin(test_order_ids)].copy()
    log.add("lines", "drop lines whose order is missing (deleted test orders)", orphan.sum())

    li["qty"] = li["Lineitem quantity"].astype(int)
    li["line_gross_local"] = li["qty"] * li["Lineitem price"].astype(float)
    li["line_disc_local"] = li["Lineitem discount"].astype(float)
    check = li.groupby("Order ID")["line_gross_local"].sum().reindex(o["Id"])
    assert np.nanmax(np.abs(check.values - o["Subtotal"].values)) < 0.01, "line items do not reconcile to order subtotals"

    li = li.merge(o[["Id", "order_ts", "ex_tax_factor", "fx_rate"]], left_on="Order ID", right_on="Id", how="inner").drop(columns="Id")
    li["line_gross_usd"] = (li["line_gross_local"] * li["ex_tax_factor"] * li["fx_rate"]).round(2)
    li["line_discount_usd"] = (li["line_disc_local"] * li["ex_tax_factor"] * li["fx_rate"]).round(2)
    li["line_net_usd"] = li["line_gross_usd"] - li["line_discount_usd"]
    li = pd.merge_asof(li.sort_values("order_ts"), cost_history.sort_values("valid_from"),
                       left_on="order_ts", right_on="valid_from", by="sku", direction="backward").drop(columns="valid_from")
    assert li["unit_cost_usd"].notna().all()
    li["line_cogs_usd"] = (li["qty"] * li["unit_cost_usd"]).round(2)
    li = li.merge(dim_product[["sku", "product_title", "category"]], on="sku", how="left")

    per_order = li.groupby("Order ID").agg(units=("qty", "sum"), cogs_usd=("line_cogs_usd", "sum"))
    o = o.merge(per_order, left_on="Id", right_index=True, how="left")
    return o, li


def apply_refunds(raw, o, log):
    r = raw["refunds"].copy()
    dup = r.duplicated()
    r = r[~dup].copy()
    log.add("refunds", "drop exact duplicate rows", dup.sum())
    assert r["Refund ID"].is_unique
    r["amount_local"] = r["Amount"].astype(float)
    log.add("refunds", "negative refund amounts made positive", (r["amount_local"] < 0).sum())
    r["amount_local"] = r["amount_local"].abs()

    r = r.merge(o[["Id", "Total", "net_sales_usd", "fx_rate", "is_cancelled"]], left_on="Order ID", right_on="Id", how="inner")
    net_share = (r["net_sales_usd"] / r["fx_rate"]) / r["Total"].where(r["Total"] > 0, np.nan)
    r["refund_usd"] = np.minimum(r["amount_local"] * net_share.fillna(0) * r["fx_rate"], r["net_sales_usd"]).round(2)
    refunds = r[~r["is_cancelled"]].groupby("Order ID")["refund_usd"].sum()
    o["refund_usd"] = o["Id"].map(refunds).fillna(0).clip(upper=o["net_sales_usd"])
    o.loc[o["is_cancelled"], "refund_usd"] = 0.0
    o["net_revenue_usd"] = np.where(o["is_cancelled"], 0.0, o["net_sales_usd"] - o["refund_usd"]).round(2)
    return o


def apply_fulfilment(raw, o, log):
    fr, pw = raw["fulfillright"].copy(), raw["parcelwise"].copy()
    dup_pw, dup_fr = pw.duplicated(), fr.duplicated()
    pw, fr = pw[~dup_pw], fr[~dup_fr]
    log.add("fulfillment", "drop exact duplicate invoice rows (Parcelwise)", dup_pw.sum())
    log.add("fulfillment", "drop exact duplicate invoice rows (FulfillRight)", dup_fr.sum())
    ff = pd.concat([
        pd.DataFrame({"order_number": fr["Order #"].str.lstrip("#"), "is_reship": fr["Service"].str.startswith("RESHIP"),
                      "total_cost_usd": fr["Total"].astype(float)}),
        pd.DataFrame({"order_number": pw["client_order_ref"].str.replace("EMB-", "", regex=False),
                      "is_reship": pw["is_reship"] == "Y", "total_cost_usd": pw["total_cost_usd"].astype(float)}),
    ], ignore_index=True)
    log.add("fulfillment", "reship rows kept as real cost", ff["is_reship"].sum())
    o["order_number"] = o["Name"].str.lstrip("#")
    assert ff["order_number"].isin(o["order_number"]).all(), "every shipment must join to an order"
    o["fulfillment_cost_usd"] = o["order_number"].map(ff.groupby("order_number")["total_cost_usd"].sum()).fillna(0.0)
    return o


def attribute_channels(o, log):
    """Last-click channel per order: POS -> UTM -> ad click ID -> referrer -> Direct."""
    params = o["Landing Site"].map(lambda url: parse_qs(urlparse(url).query))
    ref_host = o["Referring Site"].map(lambda url: urlparse(url).netloc.lower() if url else "")
    o["referrer_host"] = ref_host.str.replace(r"^(www\.|l\.|m\.)", "", regex=True)

    def utm(key):
        return params.map(lambda d: d.get(key, [""])[0])

    src_raw, med_raw, camp_raw = utm("utm_source"), utm("utm_medium"), utm("utm_campaign")
    log.add("orders", "utm_source / utm_medium in mixed case lower-cased",
            ((src_raw != src_raw.str.lower()) | (med_raw != med_raw.str.lower())).sum())
    source_aliases = {
        "facebook": "meta", "fb": "meta", "meta": "meta", "instagram": "meta", "ig": "meta",
        "google": "google", "adwords": "google", "google_ads": "google",
        "tiktok": "tiktok", "tt": "tiktok", "pinterest": "pinterest",
        "email": "email", "flows": "email", "newsletter": "email", "sms": "sms",
        "affiliate": "affiliate", "aff": "affiliate", "partner": "affiliate", "": "",
    }
    src_lower = src_raw.str.strip().str.lower()
    o["utm_source"] = src_lower.map(source_aliases)
    assert o["utm_source"].notna().all()
    log.add("orders", "utm_source aliases standardised", (src_lower != o["utm_source"]).sum())
    medium_aliases = {"cpc": "paid", "ppc": "paid", "paid": "paid", "paid_social": "paid", "email": "email", "sms": "sms",
                      "affiliate": "affiliate", "influencer": "influencer", "social": "social", "": ""}
    med_lower = med_raw.str.strip().str.lower()
    o["utm_medium"] = med_lower.map(medium_aliases)
    assert o["utm_medium"].notna().all()
    log.add("orders", "paid mediums standardised (cpc / ppc / paid_social -> paid)", (med_lower != o["utm_medium"]).sum())
    camp = camp_raw.str.strip().str.lower()
    log.add("orders", "'+' restored in campaign names (decoded as a space)", camp.str.contains(" ").sum())
    o["utm_campaign"] = camp.str.replace(" ", "+", regex=False)

    click_ids = {"gclid": "google", "fbclid": "meta", "ttclid": "tiktok", "epik": "pinterest"}
    o["click_id_platform"] = params.map(lambda d: next((v for k, v in click_ids.items() if k in d), ""))

    search = {"google.com", "bing.com", "duckduckgo.com", "search.yahoo.com"}
    social = {"instagram.com", "facebook.com", "tiktok.com", "pinterest.com", "reddit.com"}
    affiliates = {"dealnest.com", "homefindsdaily.com", "savvyspender.com", "thecozyedit.com"}
    s, m = o["utm_source"], o["utm_medium"]
    has_utm = s != ""
    paid = has_utm & (m == "paid")
    click = ~has_utm & (o["click_id_platform"] != "")
    ref_only = ~has_utm & ~click & (o["referrer_host"] != "")
    rules = [
        ("1 POS", o["Source"] == "pos", "Pop-up event"),
        ("2 UTM", paid & (s == "google"), "Google Ads"),
        ("2 UTM", paid & (s == "meta"), "Meta Ads"),
        ("2 UTM", paid & (s == "tiktok"), "TikTok Ads"),
        ("2 UTM", paid & (s == "pinterest"), "Pinterest Ads"),
        ("2 UTM", has_utm & (m == "influencer"), "Influencer"),
        ("2 UTM", has_utm & (m == "affiliate"), "Affiliate"),
        ("2 UTM", has_utm & (m == "email"), "Email"),
        ("2 UTM", has_utm & (m == "sms"), "SMS"),
        ("2 UTM", has_utm & (m == "social"), "Organic social"),
        ("3 Click ID", click & (o["click_id_platform"] == "google"), "Google Ads"),
        ("3 Click ID", click & (o["click_id_platform"] == "meta"), "Meta Ads"),
        ("3 Click ID", click & (o["click_id_platform"] == "tiktok"), "TikTok Ads"),
        ("3 Click ID", click & (o["click_id_platform"] == "pinterest"), "Pinterest Ads"),
        ("4 Referrer", ref_only & o["referrer_host"].isin(search), "Organic search"),
        ("4 Referrer", ref_only & o["referrer_host"].isin(social), "Organic social"),
        ("4 Referrer", ref_only & o["referrer_host"].isin(affiliates), "Affiliate"),
        ("4 Referrer", ref_only, "Referral"),
    ]
    o["channel"] = np.select([c for _, c, _ in rules], [ch for _, _, ch in rules], default="Direct")
    o["attribution_rule"] = np.select([c for _, c, _ in rules], [r for r, _, _ in rules], default="5 Direct")
    unhandled = has_utm & (o["Source"] != "pos") & (o["attribution_rule"] != "2 UTM")
    assert not unhandled.any()
    log.add("orders", "Google ad clicks with a gclid but no UTM tags credited to Google Ads",
            ((o["attribution_rule"] == "3 Click ID") & (o["channel"] == "Google Ads")).sum())

    o["channel_group"] = o["channel"].map(CHANNEL_GROUP)
    assert o["channel_group"].notna().all()
    o["campaign"] = np.where(o["channel"] == "Pop-up event", o["Location"], o["utm_campaign"])
    camp = o["utm_campaign"]
    o["campaign_type"] = np.select([
        (o["channel"] == "Google Ads") & camp.str.startswith("search_brand"),
        (o["channel"] == "Google Ads") & camp.str.startswith("search_nonbrand"),
        (o["channel"] == "Google Ads") & camp.str.startswith("pmax"),
        (o["channel"] == "Google Ads") & camp.str.startswith("shopping"),
        (o["channel"] == "Google Ads") & (camp == ""),
        (o["channel"] == "Meta Ads") & camp.str.startswith("pros_"),
        (o["channel"] == "Meta Ads") & camp.str.startswith("rt_"),
        o["channel"].isin(["TikTok Ads", "Pinterest Ads"]),
    ], ["Search - Brand", "Search - Non-brand", "Performance Max", "Shopping", "Untagged",
        "Prospecting", "Retargeting", "Prospecting"], default="")
    paid_channels = ["Google Ads", "Meta Ads", "TikTok Ads", "Pinterest Ads"]
    assert not (o["channel"].isin(paid_channels) & (o["campaign_type"] == "")).any()
    return o


CHANNEL_GROUP = {
    "Google Ads": "Paid ads", "Meta Ads": "Paid ads", "TikTok Ads": "Paid ads", "Pinterest Ads": "Paid ads",
    "Influencer": "Partners", "Affiliate": "Partners", "Pop-up event": "Partners",
    "Email": "Owned", "SMS": "Owned",
    "Organic search": "Organic", "Organic social": "Organic", "Referral": "Organic", "Direct": "Organic",
}


def finish_orders(raw, o):
    """Validity, order sequence, discount type, payment fees and contribution margin."""
    o = o.sort_values(["order_ts", "Id"]).reset_index(drop=True)
    o["is_valid"] = o["in_scope"] & ~o["is_cancelled"]
    valid = o[o["is_valid"]]
    o["customer_order_seq"] = valid.groupby("customer_key").cumcount() + 1
    o["is_first_order"] = o["customer_order_seq"] == 1

    costs = raw["other_costs"]
    influencer_codes = set(costs.loc[costs["category"] == "Influencer", "notes"].str.extract(r"code (\w+)")[0].dropna())
    code_ = o["Discount Code"].str.strip().str.upper()
    o["discount_code"] = code_
    o["discount_type"] = np.select(
        [code_ == "", code_.str.startswith("WELCOME"), code_.str.startswith("THANKYOU"), code_.str.startswith("BFCM"),
         code_.str.startswith("SUMMER") | code_.str.startswith("MOM"), code_.str.startswith("POPUP"),
         code_.isin(influencer_codes), code_.str.endswith("12")],
        ["None", "Welcome", "Loyalty", "Black Friday", "Seasonal sale", "Pop-up", "Influencer", "Affiliate"], default="Other")

    online = o["Source"] == "web"
    o["payment_fee_usd"] = np.select([o["financial_status"] == "voided", online, o["Source"] == "pos"],
                                     [0.0, o["total_charged_usd"] * 0.029 + 0.30, o["total_charged_usd"] * 0.027], 0.0).round(2)
    o.loc[o["is_cancelled"], ["cogs_usd", "shipping_revenue_usd"]] = 0.0
    o["contribution_margin_usd"] = (o["net_revenue_usd"] + o["shipping_revenue_usd"] - o["cogs_usd"]
                                    - o["fulfillment_cost_usd"] - o["payment_fee_usd"]).round(2)
    o["order_date"] = o["order_ts"].dt.normalize().astype("datetime64[ns]")
    return o


def order_tables(o, li, c):
    fact_orders = o.rename(columns={
        "Id": "order_id", "Currency": "currency", "Shipping Country": "country", "Source": "source", "Location": "pos_location",
    })[[
        "order_id", "order_number", "order_ts", "order_date", "order_month",
        "customer_key", "customer_order_seq", "is_first_order",
        "country", "currency", "fx_rate", "gross_sales_usd", "discount_usd", "net_sales_usd", "refund_usd", "net_revenue_usd",
        "shipping_revenue_usd", "cogs_usd", "fulfillment_cost_usd", "payment_fee_usd", "contribution_margin_usd", "units",
        "financial_status", "is_cancelled", "is_wholesale", "in_scope", "is_valid",
        "source", "pos_location", "discount_code", "discount_type",
        "attribution_rule", "channel", "channel_group", "campaign", "campaign_type", "utm_campaign",
    ]].copy()
    fact_orders["customer_order_seq"] = fact_orders["customer_order_seq"].astype("Int64")

    fact_order_lines = li.rename(columns={"Line Item ID": "order_line_id", "Order ID": "order_id"})[[
        "order_line_id", "order_id", "sku", "product_title", "category", "qty",
        "line_gross_usd", "line_discount_usd", "line_net_usd", "unit_cost_usd", "line_cogs_usd",
    ]].merge(fact_orders[["order_id", "order_date", "customer_key", "is_first_order", "is_valid"]], on="order_id", how="inner")

    first_lines = fact_order_lines[fact_order_lines["is_first_order"]]
    top_line = (first_lines.sort_values(["order_id", "line_net_usd", "order_line_id"], ascending=[True, False, True])
                .drop_duplicates("order_id").set_index("customer_key"))
    firsts = fact_orders[fact_orders["is_first_order"]].set_index("customer_key")
    acct = c.groupby("customer_key").agg(n_accounts=("Customer ID", "count"), accepts_email=("accepts_email", "max"),
                                         accepts_sms=("accepts_sms", "max"))
    dim_customers = firsts[[
        "order_id", "order_date", "order_month", "country", "channel", "channel_group", "campaign", "campaign_type",
        "discount_code", "discount_type", "net_revenue_usd", "contribution_margin_usd", "units",
    ]].rename(columns={
        "order_id": "first_order_id", "order_date": "first_order_date", "order_month": "cohort_month",
        "country": "first_order_country", "channel": "acquisition_channel", "channel_group": "acquisition_channel_group",
        "campaign": "acquisition_campaign", "campaign_type": "acquisition_campaign_type",
        "discount_code": "first_discount_code", "discount_type": "first_discount_type",
        "net_revenue_usd": "first_order_net_revenue_usd", "contribution_margin_usd": "first_order_margin_usd",
        "units": "first_order_units",
    }).join(top_line[["sku", "product_title", "category"]].rename(columns={
        "sku": "first_product_sku", "product_title": "first_product", "category": "first_product_category"}))
    dim_customers = dim_customers.join(acct, how="left")
    dim_customers["n_accounts"] = dim_customers["n_accounts"].fillna(0).astype(int)
    dim_customers["is_guest_only"] = dim_customers.index.str.startswith("guest:")
    dim_customers = dim_customers.rename_axis("customer_key").reset_index().sort_values("first_order_date").reset_index(drop=True)
    return fact_orders, fact_order_lines, dim_customers


# ---------------------------------------------------------------- marketing spend

def clean_spend(raw, o, log):
    """Daily ad-platform spend and the finance sheet's monthly off-platform costs, combined into spend_monthly."""
    utm_campaigns = o[o["utm_campaign"] != ""].groupby("channel")["utm_campaign"].apply(set).to_dict()

    g = raw["google"].copy()
    is_total = g["Day"].str.startswith("Total:")
    google_totals = g[is_total].set_index("Day")
    g = g[~is_total].copy()
    log.add("google", "remove report total rows (kept as control totals)", is_total.sum())
    log.add("google", "conversions shown as '--' set to 0", (g["Conversions"] == "--").sum())
    g["date"] = pd.to_datetime(g["Day"], format="%Y-%m-%d")
    assert (g["Currency code"] == "USD").all()
    for col, new in [("Cost", "spend_usd"), ("Impr.", "impressions"), ("Clicks", "clicks"),
                     ("Conversions", "platform_conversions"), ("Conv. value", "platform_conversion_value_usd")]:
        g[new] = to_num(g[col])
    g["campaign_key"] = (g["Campaign"].str.lower().str.replace(r"\s*[|&]\s*", "_", regex=True)
                         .str.replace(r"\s+", "_", regex=True).str.replace("_+", "_", regex=True))
    g["campaign_type"] = np.select(
        [g["campaign_key"].str.startswith("search_brand"), g["campaign_key"].str.startswith("search_nonbrand"),
         g["Campaign type"] == "Performance Max", g["Campaign type"] == "Shopping"],
        ["Search - Brand", "Search - Non-brand", "Performance Max", "Shopping"], default="")
    assert (g["campaign_type"] != "").all()
    assert set(g["campaign_key"]) == utm_campaigns["Google Ads"]
    assert abs(g["spend_usd"].sum() - to_num(google_totals["Cost"]).iloc[0]) <= 1.0, "Google spend vs report total"

    m = raw["meta"].copy()
    dup = m.duplicated()
    m = m[~dup].copy()
    log.add("meta", "drop exact duplicate campaign-day rows", dup.sum())
    assert not m.duplicated(["Reporting starts", "Campaign name"]).any()
    m["date"] = pd.to_datetime(m["Reporting starts"], format="%Y-%m-%d")
    for col, new in [("Amount spent (USD)", "spend_usd"), ("Impressions", "impressions"), ("Link clicks", "clicks"),
                     ("Purchases", "platform_conversions"), ("Purchases conversion value", "platform_conversion_value_usd")]:
        m[new] = to_num(m[col])
    m["campaign_key"] = m["Campaign name"].str.strip().str.lower()
    relaunch = m["campaign_key"] == "pros_adv+_shopping_v2"
    m.loc[relaunch, "campaign_key"] = "pros_advantage+_shopping"
    log.add("meta", "relaunched campaign (v2) mapped to its original tracking tag", relaunch.sum())
    m["campaign_type"] = np.select([m["campaign_key"].str.startswith("pros_"), m["campaign_key"].str.startswith("rt_")],
                                   ["Prospecting", "Retargeting"], default="")
    assert (m["campaign_type"] != "").all()
    assert set(m["campaign_key"]) == utm_campaigns["Meta Ads"]

    t = raw["tiktok"].copy()
    assert not t.duplicated(["stat_time_day", "campaign_name"]).any()
    t["date"] = pd.to_datetime(t["stat_time_day"], format="%Y-%m-%d %H:%M:%S")
    for col, new in [("spend", "spend_usd"), ("impressions", "impressions"), ("clicks", "clicks"),
                     ("conversions", "platform_conversions"), ("total_purchase_value", "platform_conversion_value_usd")]:
        t[new] = to_num(t[col])
    t["campaign_key"] = t["campaign_name"].str.strip().str.lower()
    t["campaign_type"] = "Prospecting"
    assert set(t["campaign_key"]) == utm_campaigns["TikTok Ads"]

    cols = ["date", "channel", "campaign_key", "campaign_type", "spend_usd", "impressions", "clicks",
            "platform_conversions", "platform_conversion_value_usd"]
    spend_daily = pd.concat([g.assign(channel="Google Ads")[cols], m.assign(channel="Meta Ads")[cols],
                             t.assign(channel="TikTok Ads")[cols]], ignore_index=True)
    spend_daily = spend_daily.sort_values(["date", "channel", "campaign_key"]).reset_index(drop=True)
    spend_daily["month"] = spend_daily["date"].dt.to_period("M").astype(str)
    for ch, d in spend_daily.groupby("channel"):
        assert len(pd.date_range(d["date"].min(), DATA_END).difference(d["date"].unique())) == 0, f"{ch} has missing days"

    oc = raw["other_costs"].copy()
    dup = oc.duplicated()
    log.add("other_costs", "drop duplicated invoice line", dup.sum())
    oc = oc[~dup].copy()
    month_raw = oc["month"].str.strip()
    iso = month_raw.str.fullmatch(r"\d{4}-\d{2}")
    oc["month"] = np.where(iso, month_raw, pd.to_datetime(month_raw.where(~iso), format="%b %Y").dt.strftime("%Y-%m"))
    log.add("other_costs", "months written as 'Apr 2023' converted to YYYY-MM", (~iso).sum())
    amt = oc["amount_usd"].str.strip()
    oc["spend_usd"] = pd.to_numeric(amt.str.replace(r"[$,]", "", regex=True))
    log.add("other_costs", "parse money stored as text ($1,350.00)", amt.str.contains(r"[$,]").sum())
    log.add("other_costs", "credit notes kept as negative cost", (oc["spend_usd"] < 0).sum())
    category = {  # finance category -> (channel, channel group, cost type, campaign type)
        "Influencer": ("Influencer", "Partners", "Partner fees", ""),
        "Affiliate": ("Affiliate", "Partners", "Partner fees", ""),
        "Events": ("Pop-up event", "Partners", "Partner fees", ""),
        "Paid Social": ("Pinterest Ads", "Paid ads", "Media", "Prospecting"),
        "Creative": ("Creative production", "Support", "Support costs", ""),
        "SEO / Content": ("SEO agency", "Support", "Support costs", ""),
        "Software": ("Email & SMS platform", "Support", "Support costs", ""),
    }
    assert not set(oc["category"]) - set(category), "unmapped finance categories"
    oc[["channel", "channel_group", "cost_type", "campaign_type"]] = pd.DataFrame(oc["category"].map(category).tolist(), index=oc.index)

    platform_monthly = (spend_daily.groupby(["month", "channel", "campaign_type"], as_index=False)
                        [["spend_usd", "impressions", "clicks", "platform_conversions", "platform_conversion_value_usd"]].sum())
    platform_monthly["channel_group"] = "Paid ads"
    platform_monthly["cost_type"] = "Media"
    platform_monthly["source"] = platform_monthly["channel"].str.replace(" Ads", "", regex=False) + " report"
    other_monthly = (oc.groupby(["month", "channel", "channel_group", "cost_type", "campaign_type"], as_index=False)["spend_usd"].sum()
                     .assign(source="Finance sheet"))
    spend_monthly = pd.concat([platform_monthly, other_monthly], ignore_index=True)[[
        "month", "channel", "channel_group", "cost_type", "campaign_type", "source", "spend_usd",
        "impressions", "clicks", "platform_conversions", "platform_conversion_value_usd",
    ]].sort_values(["month", "cost_type", "channel", "campaign_type"]).reset_index(drop=True)
    source_total = g["spend_usd"].sum() + m["spend_usd"].sum() + t["spend_usd"].sum() + oc["spend_usd"].sum()
    assert abs(spend_monthly["spend_usd"].sum() - source_total) < 0.01
    return spend_daily, spend_monthly


# ---------------------------------------------------------------- entry point

def export(df, path):
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_float_dtype(out[col]):
            out[col] = out[col].round(4)
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            has_time = (out[col].dropna().dt.normalize() != out[col].dropna()).any()
            out[col] = out[col].dt.strftime("%Y-%m-%d %H:%M:%S" if has_time else "%Y-%m-%d")
    out.to_csv(path, index=False)


def build(raw_dir="data/raw", out_dir="data/processed"):
    """Clean every raw export and write the analysis tables. Returns them as a dict of DataFrames."""
    raw_dir, out_dir = Path(raw_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = {name: pd.read_csv(raw_dir / f, dtype=str, keep_default_na=False) for name, f in FILES.items()}
    raw["google"] = pd.read_csv(raw_dir / "google_ads_campaign_report.csv", dtype=str, keep_default_na=False, skiprows=2)
    log = CleaningLog()

    o = clean_orders(raw, log)
    c = clean_customers(raw, log)
    o, c, all_order_ids, test_order_ids = resolve_identities(o, c, log)
    o = convert_currency(o, raw, log)
    dim_product, cost_history = clean_products(raw, log)
    o, li = clean_lines(raw, o, dim_product, cost_history, all_order_ids, test_order_ids, log)
    o = apply_refunds(raw, o, log)
    o = apply_fulfilment(raw, o, log)
    o = attribute_channels(o, log)
    o = finish_orders(raw, o)
    fact_orders, fact_order_lines, dim_customers = order_tables(o, li, c)
    spend_daily, spend_monthly = clean_spend(raw, o, log)

    tables = {"fact_orders": fact_orders, "fact_order_lines": fact_order_lines, "dim_customers": dim_customers,
              "spend_daily": spend_daily, "spend_monthly": spend_monthly, "cleaning_log": pd.DataFrame(log)}
    for name, df in tables.items():
        export(df, out_dir / f"{name}.csv")
    return tables


if __name__ == "__main__":
    for name, df in build().items():
        print(f"{name}: {len(df):,} rows")
