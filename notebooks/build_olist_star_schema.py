from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def read_csv(name):
    return pd.read_csv(RAW / name)


def write_csv(df, name):
    df.to_csv(PROCESSED / name, index=False)


def delivery_category(days):
    if pd.isna(days):
        return "Not delivered"
    if days < 0:
        return "Early"
    if days == 0:
        return "On time"
    if days <= 3:
        return "Late: 1-3 days"
    return "Late: 4+ days"


def rfm_score(series, reverse=False):
    if reverse:
        return pd.qcut(series.rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    return pd.qcut(series.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)


def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)

    customers = read_csv("olist_customers_dataset.csv")
    geolocation = read_csv("olist_geolocation_dataset.csv")
    order_items = read_csv("olist_order_items_dataset.csv")
    payments = read_csv("olist_order_payments_dataset.csv")
    reviews = read_csv("olist_order_reviews_dataset.csv")
    orders = read_csv("olist_orders_dataset.csv")
    products = read_csv("olist_products_dataset.csv")
    sellers = read_csv("olist_sellers_dataset.csv")
    category_translation = read_csv("product_category_name_translation.csv")

    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for column in date_columns:
        orders[column] = pd.to_datetime(orders[column], errors="coerce")

    item_totals = (
        order_items.groupby("order_id", as_index=False)
        .agg(
            item_count=("order_item_id", "count"),
            product_count=("product_id", "nunique"),
            product_revenue=("price", "sum"),
            freight_value=("freight_value", "sum"),
        )
    )

    payment_totals = (
        payments.groupby("order_id", as_index=False)
        .agg(
            payment_value=("payment_value", "sum"),
            payment_installments=("payment_installments", "max"),
            payment_types=("payment_type", "nunique"),
        )
    )

    review_totals = (
        reviews.groupby("order_id", as_index=False)
        .agg(
            review_score=("review_score", "mean"),
            review_count=("review_id", "count"),
        )
    )

    fact_orders = (
        orders.merge(customers, on="customer_id", how="left")
        .merge(item_totals, on="order_id", how="left")
        .merge(payment_totals, on="order_id", how="left")
        .merge(review_totals, on="order_id", how="left")
    )
    fact_orders["purchase_date"] = fact_orders["order_purchase_timestamp"].dt.normalize()
    fact_orders["purchase_month"] = fact_orders["purchase_date"].dt.to_period("M").astype(str)
    fact_orders["purchase_year"] = fact_orders["order_purchase_timestamp"].dt.year
    fact_orders["delivery_days"] = (
        fact_orders["order_delivered_customer_date"] - fact_orders["order_purchase_timestamp"]
    ).dt.days
    fact_orders["delivery_vs_estimate_days"] = (
        fact_orders["order_delivered_customer_date"] - fact_orders["order_estimated_delivery_date"]
    ).dt.days
    fact_orders["delivery_category"] = fact_orders["delivery_vs_estimate_days"].apply(delivery_category)
    fact_orders["is_delivered"] = fact_orders["order_delivered_customer_date"].notna()
    fact_orders["is_late"] = fact_orders["delivery_vs_estimate_days"] > 0
    fact_orders["product_revenue"] = fact_orders["product_revenue"].fillna(0)
    fact_orders["freight_value"] = fact_orders["freight_value"].fillna(0)
    fact_orders["gross_revenue"] = fact_orders["product_revenue"] + fact_orders["freight_value"]
    fact_orders["customer_key"] = fact_orders["customer_unique_id"]

    dim_customer = (
        customers.sort_values("customer_id")
        .drop_duplicates("customer_unique_id")
        .rename(columns={"customer_unique_id": "customer_key"})
    )
    dim_customer.insert(0, "customer_key", dim_customer.pop("customer_key"))

    dim_product = products.merge(category_translation, on="product_category_name", how="left")
    dim_product["product_category_name_english"] = dim_product[
        "product_category_name_english"
    ].fillna(dim_product["product_category_name"])

    dim_seller = sellers.copy()

    dim_date = pd.DataFrame(
        {
            "date": pd.date_range(
                fact_orders["purchase_date"].min(),
                fact_orders["purchase_date"].max(),
                freq="D",
            )
        }
    )
    dim_date["date_key"] = dim_date["date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = dim_date["date"].dt.to_period("Q").astype(str)
    dim_date["month"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.strftime("%b")
    dim_date["month_key"] = dim_date["date"].dt.strftime("%Y-%m")
    dim_date["year_month"] = dim_date["date"].dt.strftime("%Y-%m")
    dim_date["week"] = dim_date["date"].dt.isocalendar().week.astype(int)

    fact_order_items = (
        order_items.merge(orders[["order_id", "customer_id", "order_purchase_timestamp"]], on="order_id")
        .merge(customers[["customer_id", "customer_unique_id"]], on="customer_id")
        .merge(dim_product[["product_id", "product_category_name", "product_category_name_english"]], on="product_id")
        .merge(dim_seller[["seller_id", "seller_city", "seller_state"]], on="seller_id")
        .merge(reviews.groupby("order_id", as_index=False)["review_score"].mean(), on="order_id", how="left")
    )
    fact_order_items["purchase_date"] = fact_order_items["order_purchase_timestamp"].dt.normalize()
    fact_order_items["purchase_month"] = fact_order_items["purchase_date"].dt.to_period("M").astype(str)
    fact_order_items["line_revenue"] = fact_order_items["price"]
    fact_order_items["line_freight"] = fact_order_items["freight_value"]

    delivered = fact_orders[fact_orders["is_delivered"] & fact_orders["delivery_vs_estimate_days"].notna()].copy()
    delivered_valid = delivered.dropna(subset=["review_score"])

    snapshot_date = fact_orders["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    customer_orders = (
        fact_orders.dropna(subset=["customer_unique_id"])
        .groupby("customer_unique_id", as_index=False)
        .agg(
            last_purchase=("order_purchase_timestamp", "max"),
            frequency=("order_id", "nunique"),
            monetary=("product_revenue", "sum"),
        )
    )
    customer_orders["recency"] = (snapshot_date - customer_orders["last_purchase"]).dt.days
    customer_orders["r_score"] = rfm_score(customer_orders["recency"], reverse=True)
    customer_orders["f_score"] = rfm_score(customer_orders["frequency"])
    customer_orders["m_score"] = rfm_score(customer_orders["monetary"])
    customer_orders["rfm_score"] = (
        customer_orders["r_score"].astype(str)
        + customer_orders["f_score"].astype(str)
        + customer_orders["m_score"].astype(str)
    )

    def rfm_segment(row):
        r, f = row["r_score"], row["f_score"]
        if r >= 4 and f >= 4:
            return "Champions"
        if r >= 3 and f >= 3:
            return "Loyal Customers"
        if r >= 4 and f <= 2:
            return "Potential Loyalists"
        if r <= 2 and f >= 3:
            return "At Risk"
        if r <= 2 and f <= 2:
            return "Hibernating"
        return "Needs Attention"

    customer_orders["segment"] = customer_orders.apply(rfm_segment, axis=1)
    rfm_customer = customer_orders.rename(columns={"customer_unique_id": "customer_key"})

    customer_month = (
        fact_orders.dropna(subset=["customer_unique_id", "purchase_month"])
        .groupby("customer_unique_id", as_index=False)["purchase_month"]
        .min()
        .rename(columns={"purchase_month": "cohort_month"})
    )
    activity = (
        fact_orders.dropna(subset=["customer_unique_id"])
        .groupby(["customer_unique_id", "purchase_month"], as_index=False)
        .agg(order_count=("order_id", "nunique"))
        .merge(customer_month, on="customer_unique_id")
    )
    activity["cohort_index"] = (
        activity["purchase_month"].map(lambda value: pd.Period(value, freq="M"))
        - activity["cohort_month"].map(lambda value: pd.Period(value, freq="M"))
    ).apply(lambda value: value.n)
    cohort_retention = (
        activity.groupby(["cohort_month", "cohort_index"], as_index=False)["customer_unique_id"]
        .nunique()
        .rename(columns={"customer_unique_id": "active_customers"})
    )
    cohort_sizes = (
        cohort_retention.loc[cohort_retention["cohort_index"] == 0, ["cohort_month", "active_customers"]]
        .rename(columns={"active_customers": "cohort_size"})
    )
    cohort_retention = cohort_retention.merge(cohort_sizes, on="cohort_month")
    cohort_retention["retention_rate"] = (
        cohort_retention["active_customers"] / cohort_retention["cohort_size"]
    )

    monthly_kpis = (
        fact_orders.dropna(subset=["purchase_month"])
        .groupby("purchase_month", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            customers=("customer_unique_id", "nunique"),
            product_revenue=("product_revenue", "sum"),
            freight_revenue=("freight_value", "sum"),
            average_review_score=("review_score", "mean"),
        )
    )
    monthly_kpis["aov"] = monthly_kpis["product_revenue"] / monthly_kpis["orders"]

    category_performance = (
        fact_order_items.groupby("product_category_name_english", as_index=False)
        .agg(
            revenue=("line_revenue", "sum"),
            freight=("line_freight", "sum"),
            units=("order_item_id", "count"),
            average_review_score=("review_score", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )

    seller_performance = (
        fact_order_items.groupby(["seller_id", "seller_city", "seller_state"], as_index=False)
        .agg(
            revenue=("line_revenue", "sum"),
            units=("order_item_id", "count"),
            orders=("order_id", "nunique"),
            average_review_score=("review_score", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )

    geo_state = (
        fact_orders.dropna(subset=["customer_state"])
        .groupby("customer_state", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            customers=("customer_unique_id", "nunique"),
            revenue=("product_revenue", "sum"),
            late_orders=("is_late", "sum"),
            average_review_score=("review_score", "mean"),
        )
    )
    geo_state["late_rate"] = geo_state["late_orders"] / geo_state["orders"]

    geolocation_agg = (
        geolocation.groupby(
            ["geolocation_zip_code_prefix", "geolocation_city", "geolocation_state"],
            as_index=False,
        )
        .agg(
            latitude=("geolocation_lat", "mean"),
            longitude=("geolocation_lng", "mean"),
        )
    )
    geo_state = geo_state.merge(
        geolocation_agg[
            ["geolocation_zip_code_prefix", "geolocation_city", "geolocation_state", "latitude", "longitude"]
        ].rename(columns={"geolocation_state": "customer_state"}),
        on="customer_state",
        how="left",
    ).groupby(
        ["customer_state", "orders", "customers", "revenue", "late_orders", "average_review_score", "late_rate"],
        as_index=False,
    ).agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"))

    write_csv(dim_customer, "dim_customer.csv")
    write_csv(dim_product, "dim_product.csv")
    write_csv(dim_seller, "dim_seller.csv")
    write_csv(dim_date, "dim_date.csv")
    write_csv(fact_orders, "fact_orders.csv")
    write_csv(fact_order_items, "fact_order_items.csv")
    write_csv(rfm_customer, "rfm_customer.csv")
    write_csv(cohort_retention, "cohort_retention.csv")
    write_csv(monthly_kpis, "monthly_kpis.csv")
    write_csv(category_performance, "category_performance.csv")
    write_csv(seller_performance, "seller_performance.csv")
    write_csv(geo_state, "geo_state.csv")

    pearson = delivered_valid["delivery_vs_estimate_days"].corr(delivered_valid["review_score"], method="pearson")
    spearman = delivered_valid["delivery_vs_estimate_days"].corr(delivered_valid["review_score"], method="spearman")

    first_purchase = (
        fact_orders.dropna(subset=["customer_unique_id"])
        .groupby("customer_unique_id", as_index=False)["purchase_date"]
        .min()
        .rename(columns={"purchase_date": "first_purchase_date"})
    )
    repeat_customer_ids = (
        fact_orders.groupby("customer_unique_id", as_index=False)["order_id"].nunique()
        .query("order_id > 1")["customer_unique_id"]
    )
    repeat_rate = len(repeat_customer_ids) / fact_orders["customer_unique_id"].nunique()
    revenue = fact_orders["product_revenue"].sum()
    order_count = fact_orders["order_id"].nunique()

    month_one = cohort_retention[
        (cohort_retention["cohort_index"] == 1)
        & (cohort_retention["cohort_size"] >= 50)
    ]
    if month_one.empty:
        highest_cohort_text = "No month-1 cohort with at least 50 customers"
    else:
        highest_cohort = month_one.sort_values("retention_rate", ascending=False).iloc[0]
        highest_cohort_text = (
            f"{highest_cohort['cohort_month']} "
            f"({highest_cohort['retention_rate']:.1%}; "
            f"cohort size {highest_cohort['cohort_size']:,.0f})"
        )

    findings = f"""# Olist Project Findings

## Executive headline
- **{order_count:,} total orders** generated **R${revenue:,.0f}** in product revenue.
- **Repeat-purchase rate:** {repeat_rate:.1%}.
- **Late delivery rate:** {delivered["is_late"].mean():.1%} among delivered orders.
- **Average review score:** {delivered_valid["review_score"].mean():.2f}/5.
- Delivery delay and review score correlation: Pearson **{pearson:.3f}** and Spearman **{spearman:.3f}**.

## Top category opportunities

{category_performance.head(10).to_markdown(index=False, floatfmt=".2f")}

## RFM segments

{rfm_customer["segment"].value_counts().to_frame("customers").to_markdown()}

## Repeat purchase and retention

- RFM analysis uses snapshot date **{snapshot_date.date()}**, and scores customers on recency, frequency, and monetary value.
- Cohort month and month-index outputs are included in `cohort_retention.csv`.
- Best month-1 retention among cohorts with at least 50 customers: **{highest_cohort_text}**

## State-level logistics

{geo_state.sort_values("late_rate", ascending=False).head(10)[["customer_state", "orders", "revenue", "late_rate", "average_review_score"]].to_markdown(index=False, floatfmt=".2f")}

## Methodology
- Revenue = sum of item `price`; freight is reported separately.
- AOV = product revenue divided by distinct orders.
- Repeat customer = a unique customer with more than one order.
- Late delivery = delivered customer date minus estimated delivery date, in days.
- Cohort retention = distinct customers active in a month divided by cohort size.
- Correlation uses delivered orders with a review score.

## Caveats
- Olist is a historical marketplace dataset; findings are descriptive, not causal.
- The dataset may contain missing delivery and review fields.
- A negative delay indicates delivery before the estimated date.
"""
    (ROOT / "findings").mkdir(exist_ok=True)
    (ROOT / "findings" / "FINDINGS.md").write_text(findings)

    print(f"Created {len(list(PROCESSED.glob('*.csv')))} modeled CSV files")
    print(f"Orders: {order_count:,}")
    print(f"Revenue: R${revenue:,.2f}")
    print(f"Repeat rate: {repeat_rate:.1%}")
    print(f"Late delivery rate: {delivered['is_late'].mean():.1%}")
    print(f"Pearson delay/review correlation: {pearson:.3f}")


if __name__ == "__main__":
    main()
