
import streamlit as st
import pandas as pd
import sqlite3
import os

st.set_page_config(
    page_title="E-commerce Risk Analysis System",
    page_icon="📦",
    layout="wide"
)

st.markdown("""
<style>
    .stApp {
        background-color: #0B1120;
        color: #E2E8F0;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263449;
    }

    [data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    h1 {
        color: #F8FAFC !important;
        font-weight: 700 !important;
    }

    h2, h3 {
        color: #60A5FA !important;
    }

    [data-testid="stMetric"] {
        background-color: #172338;
        border: 1px solid #263B59;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #38BDF8 !important;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #263B59;
        border-radius: 10px;
    }

    div[data-testid="stPlotlyChart"],
    div[data-testid="stVegaLiteChart"],
    div[data-testid="stArrowVegaLiteChart"] {
        background-color: #111C2E;
        border-radius: 12px;
        padding: 10px;
    }

    hr {
        border-color: #263449;
    }

    .stButton button {
        background-color: #2563EB;
        color: white;
        border-radius: 8px;
        border: none;
    }
</style>
""", unsafe_allow_html=True)


st.sidebar.title("📦 E-COMMERCE")
st.sidebar.caption("ORDER & RISK INTELLIGENCE")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard Overview",
        "Delivery Analysis",
        "Seller Performance",
        "Payment Analysis",
        "Customer Reviews",
        "Risk Analysis"
    ]
)

st.sidebar.divider()
st.sidebar.caption("DATA SOURCE")
st.sidebar.write("Olist E-commerce Dataset")
st.sidebar.caption("Historical data | 2016–2018")

os.makedirs("database", exist_ok=True)

db_path = "database/ecommerce.db"

if not os.path.exists(db_path):

    files = {
        "orders": "cleaned_data/orders.csv",
        "order_items": "cleaned_data/order_items.csv",
        "sellers": "cleaned_data/sellers.csv",
        "customers": "cleaned_data/customers.csv",
        "payments": "cleaned_data/payments.csv",
        "products": "cleaned_data/products.csv",
        "reviews": "cleaned_data/reviews.csv"
    }

    conn = sqlite3.connect(db_path)

    for table_name, file_path in files.items():
        df = pd.read_csv(file_path)
        df.to_sql(table_name, conn, if_exists="replace", index=False)

    conn.close()

conn = sqlite3.connect(db_path)
orders = pd.read_sql_query("SELECT * FROM orders", conn)
conn.close()

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"]
)

orders["order_estimated_delivery_date"] = pd.to_datetime(
    orders["order_estimated_delivery_date"]
)

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)


if page == "Dashboard Overview":

    st.title("📦 E-commerce Analytics Dashboard")

    st.write(
        "Monitor order activity, delivery performance and business operations "
        "using historical Olist e-commerce data."
    )

    delivered = orders[
        orders["order_status"] == "delivered"
    ].copy()

    valid_delivery = delivered.dropna(
        subset=[
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ]
    ).copy()

    valid_delivery["delay_days"] = (
        valid_delivery["order_delivered_customer_date"].dt.normalize()
        - valid_delivery["order_estimated_delivery_date"].dt.normalize()
    ).dt.days

    late = valid_delivery[valid_delivery["delay_days"] > 0]
    on_time = valid_delivery[valid_delivery["delay_days"] <= 0]

    total_orders = len(orders)
    delivered_count = len(delivered)
    late_count = len(late)
    on_time_count = len(on_time)

    st.divider()

    st.subheader("Business Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Orders", f"{total_orders:,}")
    col2.metric("Delivered Orders", f"{delivered_count:,}")
    col3.metric("Late Deliveries", f"{late_count:,}")
    col4.metric(
        "Delivery Success Rate",
        f"{delivered_count / total_orders * 100:.2f}%"
    )

    st.divider()

    st.subheader("Delivery Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "On-Time / Early Orders",
        f"{on_time_count:,}"
    )

    col2.metric(
        "Late Delivery Rate",
        f"{late_count / len(valid_delivery) * 100:.2f}%"
        if len(valid_delivery) else "0%"
    )

    col3.metric(
        "Average Late Delay",
        f"{late['delay_days'].mean():.2f} days"
        if len(late) else "0 days"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Order Status Distribution")

        status_counts = orders["order_status"].value_counts()

        st.bar_chart(status_counts)

    with right:
        st.subheader("Delivery Status Distribution")

        delivery_counts = pd.Series({
            "On Time / Early": on_time_count,
            "Late": late_count
        })

        st.bar_chart(delivery_counts)

    st.divider()

    st.subheader("Monthly Order Trend")

    monthly_orders = orders.dropna(
        subset=["order_purchase_timestamp"]
    ).copy()

    monthly_orders["purchase_month"] = (
        monthly_orders["order_purchase_timestamp"]
        .dt.to_period("M").astype(str)
    )

    monthly_trend = monthly_orders.groupby(
        "purchase_month"
    ).size()

    st.line_chart(monthly_trend)

    st.divider()

    st.subheader("Key Business Observations")

    st.write(
        f"- {delivered_count:,} out of {total_orders:,} orders "
        "are marked as delivered in the dataset."
    )

    st.write(
        f"- {late_count:,} delivered orders arrived after their "
        "estimated delivery date."
    )

    st.write(
        f"- {on_time_count:,} delivered orders arrived on time or early."
    )

    st.caption(
        "Analysis is based on historical Olist data, not live e-commerce operations."
    )

elif page == "Delivery Analysis":

    st.title("🚚 Delivery Performance Analysis")
    st.write("Explore delivery delays, on-time performance and monthly trends.")

    delivery_data = orders[
        orders["order_status"] == "delivered"
    ].copy()

    delivery_data = delivery_data.dropna(
        subset=[
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "order_purchase_timestamp"
        ]
    )

    delivery_data["delay_days"] = (
        delivery_data["order_delivered_customer_date"].dt.normalize()
        - delivery_data["order_estimated_delivery_date"].dt.normalize()
    ).dt.days

    delivery_data["delivery_status"] = delivery_data["delay_days"].apply(
        lambda x: "Late" if x > 0 else "On Time / Early"
    )

    delivery_data["purchase_month"] = (
        delivery_data["order_purchase_timestamp"]
        .dt.to_period("M").astype(str)
    )

    st.divider()

    start_date = delivery_data["order_purchase_timestamp"].min().date()
    end_date = delivery_data["order_purchase_timestamp"].max().date()

    date_range = st.date_input(
        "Filter by Order Purchase Date",
        value=(start_date, end_date),
        min_value=start_date,
        max_value=end_date
    )

    if len(date_range) == 2:

        filtered = delivery_data[
            (delivery_data["order_purchase_timestamp"].dt.date >= date_range[0]) &
            (delivery_data["order_purchase_timestamp"].dt.date <= date_range[1])
        ].copy()

        late_data = filtered[filtered["delay_days"] > 0]
        on_time_data = filtered[filtered["delay_days"] <= 0]

        st.subheader("Delivery KPIs")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Delivered Orders", f"{len(filtered):,}")
        col2.metric("Late Orders", f"{len(late_data):,}")
        col3.metric(
            "On-Time / Early",
            f"{len(on_time_data):,}"
        )
        col4.metric(
            "Late Delivery Rate",
            f"{len(late_data) / len(filtered) * 100:.2f}%"
            if len(filtered) else "0%"
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Delivery Status Distribution")
            st.bar_chart(filtered["delivery_status"].value_counts())

        with right:
            st.subheader("Late Delay Distribution")
            st.bar_chart(
                late_data["delay_days"].value_counts().sort_index()
            )

        st.divider()

        st.subheader("Monthly Late Delivery Trend")

        monthly = filtered.groupby("purchase_month").agg(
            total_orders=("order_id", "count"),
            late_orders=("delay_days", lambda x: (x > 0).sum())
        )

        monthly["late_rate"] = (
            monthly["late_orders"] / monthly["total_orders"] * 100
        )

        st.line_chart(monthly[["late_rate"]])

        st.divider()

        st.subheader("Delayed Order Details")

        st.dataframe(
            late_data[
                [
                    "order_id",
                    "order_purchase_timestamp",
                    "order_estimated_delivery_date",
                    "order_delivered_customer_date",
                    "delay_days"
                ]
            ].sort_values("delay_days", ascending=False),
            use_container_width=True
        )

    else:
        st.info("Please select a valid date range.")

elif page == "Seller Performance":

    st.title("🏪 Seller Performance")
    st.write("Analyse seller delivery performance and identify sellers with frequent delays.")

    conn = sqlite3.connect("database/ecommerce.db")
    order_items = pd.read_sql_query("SELECT * FROM order_items", conn)
    sellers = pd.read_sql_query("SELECT * FROM sellers", conn)
    conn.close()

    seller_data = orders[orders["order_status"] == "delivered"].copy()

    seller_data = seller_data.dropna(
        subset=[
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ]
    )

    seller_data["delay_days"] = (
        seller_data["order_delivered_customer_date"].dt.normalize()
        - seller_data["order_estimated_delivery_date"].dt.normalize()
    ).dt.days

    seller_data = pd.merge(
        seller_data,
        order_items[["order_id", "seller_id"]],
        on="order_id",
        how="inner"
    )

    seller_data = seller_data.drop_duplicates(
        subset=["order_id", "seller_id"]
    )

    performance = seller_data.groupby("seller_id").agg(
        total_orders=("order_id", "nunique"),
        late_orders=("delay_days", lambda x: (x > 0).sum()),
        average_delay=("delay_days", "mean")
    ).reset_index()

    performance["late_rate"] = (
        performance["late_orders"] / performance["total_orders"] * 100
    )

    performance = performance.merge(
        sellers[["seller_id", "seller_city", "seller_state"]],
        on="seller_id",
        how="left"
    )

    st.divider()

    st.divider()

    st.subheader("Geographical Seller Analysis")

    state_summary = performance.groupby("seller_state").agg(
        total_orders=("total_orders", "sum"),
        late_orders=("late_orders", "sum")
    )

    state_summary["late_rate"] = (
        state_summary["late_orders"] /
        state_summary["total_orders"] * 100
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Seller Orders by State")
        st.bar_chart(
            state_summary[["total_orders"]].sort_values(
                "total_orders", ascending=False
            )
        )

    with col2:
        st.subheader("Late Delivery Rate by State")
        st.bar_chart(
            state_summary[["late_rate"]].sort_values(
                "late_rate", ascending=False
            )
        )

    st.divider()

    selected_state = st.selectbox(
        "Explore Seller Cities by State",
        ["All"] + sorted(
            performance["seller_state"].dropna().unique().tolist()
        )
    )

    city_data = performance.copy()

    if selected_state != "All":
        city_data = city_data[
            city_data["seller_state"] == selected_state
        ]

    city_summary = city_data.groupby("seller_city").agg(
        total_orders=("total_orders", "sum"),
        late_orders=("late_orders", "sum")
    )

    city_summary["late_rate"] = (
        city_summary["late_orders"] /
        city_summary["total_orders"] * 100
    )

    st.subheader("City-wise Delivery Performance")

    st.dataframe(
        city_summary.sort_values(
            "late_rate", ascending=False
        ),
        use_container_width=True
    )


    min_orders = st.slider(
        "Minimum delivered orders per seller",
        1, 50, 10
    )

    filtered = performance[
        performance["total_orders"] >= min_orders
    ].copy()

    if not filtered.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric("Sellers Analysed", f"{len(filtered):,}")
        col2.metric("Total Seller Orders", f"{filtered['total_orders'].sum():,}")
        col3.metric(
            "Average Late Rate",
            f"{filtered['late_rate'].mean():.2f}%"
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Top 10 Sellers by Order Volume")
            st.bar_chart(
                filtered.nlargest(10, "total_orders").set_index("seller_id")[["total_orders"]]
            )

        with col2:
            st.subheader("10 Sellers with Highest Late Rate")
            st.bar_chart(
                filtered.nlargest(10, "late_rate").set_index("seller_id")[["late_rate"]]
            )

        st.divider()

        st.subheader("Seller Performance Details")
        st.dataframe(
            filtered.sort_values("late_rate", ascending=False),
            use_container_width=True
        )

    else:
        st.warning("No sellers meet this minimum order requirement.")




elif page == "Payment Analysis":

    st.title("💳 Payment Analysis")
    st.write("Analyse payment methods, transaction values and customer instalment patterns.")

    conn = sqlite3.connect("database/ecommerce.db")
    payments = pd.read_sql_query("SELECT * FROM payments", conn)
    conn.close()

    payments["payment_value"] = pd.to_numeric(
        payments["payment_value"], errors="coerce"
    )

    payments["payment_installments"] = pd.to_numeric(
        payments["payment_installments"], errors="coerce"
    )

    payments = payments.dropna(subset=["payment_value"])

    st.divider()

    total_value = payments["payment_value"].sum()
    total_records = len(payments)
    unique_orders = payments["order_id"].nunique()
    average_value = payments["payment_value"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Payment Value", f"R$ {total_value:,.2f}")
    col2.metric("Payment Records", f"{total_records:,}")
    col3.metric("Orders with Payments", f"{unique_orders:,}")
    col4.metric("Average Payment Value", f"R$ {average_value:,.2f}")

    st.divider()

    payment_summary = payments.groupby("payment_type").agg(
        total_value=("payment_value", "sum"),
        transactions=("payment_value", "count")
    ).sort_values("total_value", ascending=False)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Payment Value by Method")
        st.bar_chart(payment_summary[["total_value"]])

    with col2:
        st.subheader("Transactions by Payment Method")
        st.bar_chart(payment_summary[["transactions"]])

    st.divider()

    st.subheader("Payment Instalment Distribution")

    installment_counts = payments[
        payments["payment_installments"].notna()
    ]["payment_installments"].value_counts().sort_index()

    st.bar_chart(installment_counts)

    st.divider()

    st.subheader("Payment Method Details")

    st.dataframe(
        payment_summary.reset_index(),
        use_container_width=True
    )

    st.divider()

    st.subheader("Payment Method Comparison")

    method_comparison = payments.groupby("payment_type").agg(
        average_payment=("payment_value", "mean"),
        total_payment=("payment_value", "sum"),
        transaction_count=("payment_value", "count")
    ).sort_values("average_payment", ascending=False)

    col1, col2 = st.columns(2)

    with col1:
        st.write("Average Payment by Method")
        st.bar_chart(method_comparison[["average_payment"]])

    with col2:
        st.write("Transaction Volume by Method")
        st.bar_chart(method_comparison[["transaction_count"]])

    st.divider()

    st.subheader("Instalment Behaviour by Payment Method")

    installment_analysis = payments.groupby("payment_type").agg(
        average_installments=("payment_installments", "mean"),
        maximum_installments=("payment_installments", "max")
    ).round(2)

    st.dataframe(
        installment_analysis,
        use_container_width=True
    )


    st.subheader("Payment Transaction Records")


    selected_method = st.selectbox(
        "Filter by Payment Method",
        ["All"] + sorted(payments["payment_type"].dropna().unique().tolist())
    )

    if selected_method != "All":
        display_payments = payments[
            payments["payment_type"] == selected_method
        ]
    else:
        display_payments = payments

    st.dataframe(
        display_payments,
        use_container_width=True
    )




elif page == "Customer Reviews":

    st.title("⭐ Customer Reviews")
    st.write("Analyse customer satisfaction, review scores and negative feedback.")

    conn = sqlite3.connect("database/ecommerce.db")
    reviews = pd.read_sql_query("SELECT * FROM reviews", conn)
    conn.close()

    reviews["review_score"] = pd.to_numeric(
        reviews["review_score"], errors="coerce"
    )

    reviews = reviews.dropna(subset=["review_score"])

    st.divider()

    total_reviews = len(reviews)
    average_score = reviews["review_score"].mean()
    low_reviews = len(reviews[reviews["review_score"] <= 2])
    low_percentage = low_reviews / total_reviews * 100 if total_reviews else 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reviews", f"{total_reviews:,}")
    col2.metric("Average Rating", f"{average_score:.2f} / 5")
    col3.metric("Low Ratings (1–2)", f"{low_reviews:,}")
    col4.metric("Low Rating Percentage", f"{low_percentage:.2f}%")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Review Score Distribution")
        st.bar_chart(
            reviews["review_score"].value_counts().sort_index()
        )

    with col2:
        st.subheader("Average Rating by Score")
        score_summary = reviews.groupby("review_score").size()
        st.bar_chart(score_summary)

    st.divider()

    st.subheader("Customer Feedback")

    low_score_reviews = reviews[
        reviews["review_score"] <= 2
    ].copy()

    display_columns = [
        col for col in [
            "order_id",
            "review_score",
            "review_comment_title",
            "review_comment_message"
        ]
        if col in low_score_reviews.columns
    ]

    st.dataframe(
        low_score_reviews[display_columns],
        use_container_width=True
    )

    st.divider()

    st.subheader("Customer Ratings vs Delivery Performance")

    review_data = reviews.merge(
        orders[
            [
                "order_id",
                "order_status",
                "order_delivered_customer_date",
                "order_estimated_delivery_date"
            ]
        ],
        on="order_id",
        how="left"
    )

    review_data["delivery_status"] = "Date Unavailable"

    not_delivered = review_data["order_status"] != "delivered"

    review_data.loc[
        not_delivered, "delivery_status"
    ] = "Not Marked Delivered"

    valid_dates = (
        (review_data["order_status"] == "delivered")
        & review_data["order_delivered_customer_date"].notna()
        & review_data["order_estimated_delivery_date"].notna()
    )

    late_reviews = (
        valid_dates
        & (
            review_data["order_delivered_customer_date"].dt.normalize()
            > review_data["order_estimated_delivery_date"].dt.normalize()
        )
    )

    review_data.loc[
        late_reviews, "delivery_status"
    ] = "Late"

    review_data.loc[
        valid_dates & ~late_reviews, "delivery_status"
    ] = "On Time / Early"

    rating_comparison = review_data.groupby(
        "delivery_status"
    ).agg(
        average_rating=("review_score", "mean"),
        total_reviews=("review_score", "count")
    ).round(2)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Average Rating by Delivery Status")
        st.bar_chart(rating_comparison[["average_rating"]])

    with col2:
        st.subheader("Number of Reviews by Delivery Status")
        st.bar_chart(rating_comparison[["total_reviews"]])

    st.divider()

    st.subheader("Rating Comparison Details")

    st.dataframe(
        rating_comparison,
        use_container_width=True
    )

    st.caption(
        "This comparison shows an association between delivery status "
        "and customer ratings. It does not prove that delivery delays "
        "caused lower ratings."
    )




elif page == "Risk Analysis":

    st.title("⚠️ Order Risk Analysis")
    st.write("Identify orders with delivery delays, non-delivered statuses and poor customer ratings.")

    conn = sqlite3.connect("database/ecommerce.db")
    reviews = pd.read_sql_query("SELECT order_id, review_score FROM reviews", conn)
    conn.close()

    reviews["review_score"] = pd.to_numeric(
        reviews["review_score"], errors="coerce"
    )

    review_summary = reviews.groupby("order_id").agg(
        average_review_score=("review_score", "mean")
    ).reset_index()

    risk_data = orders.merge(
        review_summary,
        on="order_id",
        how="left"
    )

    risk_data["delay_days"] = (
        pd.to_datetime(risk_data["order_delivered_customer_date"]).dt.normalize()
        - pd.to_datetime(risk_data["order_estimated_delivery_date"]).dt.normalize()
    ).dt.days

    risk_data["not_delivered"] = (
        risk_data["order_status"] != "delivered"
    )

    risk_data["late_delivery"] = risk_data["delay_days"] > 0

    risk_data["low_rating"] = (
        risk_data["average_review_score"] <= 2
    )

    risk_data["risk_score"] = (
        risk_data["not_delivered"].astype(int)
        + risk_data["late_delivery"].fillna(False).astype(int)
        + risk_data["low_rating"].fillna(False).astype(int)
    )

    risk_data["risk_level"] = risk_data["risk_score"].map({
        0: "Low",
        1: "Medium",
        2: "High",
        3: "High"
    })

    risk_data["risk_reason"] = risk_data.apply(
        lambda row: ", ".join([
            reason for condition, reason in [
                (row["not_delivered"], "Not marked delivered"),
                (row["late_delivery"], "Late delivery"),
                (row["low_rating"], "Low customer rating")
            ] if condition
        ]) or "No risk flags",
        axis=1
    )

    st.caption("Rule-based risk indicators, not machine-learning predictions. Non-delivered statuses refer to the historical dataset, not live pending orders.")

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "High Risk Orders",
        f"{(risk_data['risk_level'] == 'High').sum():,}"
    )

    col2.metric(
        "Medium Risk Orders",
        f"{(risk_data['risk_level'] == 'Medium').sum():,}"
    )

    col3.metric(
        "Low Risk Orders",
        f"{(risk_data['risk_level'] == 'Low').sum():,}"
    )

    st.divider()

    st.subheader("Risk Level Distribution")

    st.bar_chart(
        risk_data["risk_level"].value_counts().reindex(
            ["High", "Medium", "Low"], fill_value=0
        )
    )

    st.divider()

    st.subheader("Why Are Orders Flagged?")

    flagged_orders = risk_data[
        risk_data["risk_score"] > 0
    ].copy()

    reason_counts = (
        flagged_orders["risk_reason"]
        .str.split(", ")
        .explode()
        .value_counts()
    )

    st.bar_chart(reason_counts)

    st.divider()

    st.subheader("Risk Analysis by Order Status")

    status_risk = risk_data.groupby(
        ["order_status", "risk_level"]
    ).size().unstack(fill_value=0)

    st.bar_chart(status_risk)

    st.dataframe(
        status_risk,
        use_container_width=True
    )


    st.divider()

    st.subheader("Filter Risk Orders")

    selected_risk = st.selectbox(
        "Select Risk Level",
        ["All", "High", "Medium", "Low"]
    )

    if selected_risk != "All":
        filtered_risk = risk_data[
            risk_data["risk_level"] == selected_risk
        ].copy()
    else:
        filtered_risk = risk_data.copy()

    st.metric("Orders Displayed", f"{len(filtered_risk):,}")


    st.dataframe(
    filtered_risk.sort_values(
        "risk_score", ascending=False
    )[
        [
            "order_id",
            "order_status",
            "delay_days",
            "average_review_score",
            "risk_level",
            "risk_reason"
        ]
    ],
    use_container_width=True
)




 