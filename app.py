import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="Retail Sales Forecast Dashboard",
    layout="wide"
)


@st.cache_data
def load_overall():
    return pd.read_csv("overall_weekly_forecast.csv", parse_dates=["ds"])

@st.cache_data
def load_store_forecast():
    return pd.read_csv(
        "store_weekly_forecast.csv",
        parse_dates=["ds"],
        dtype={"STORE_NUMBER": "string"},
        low_memory=False
    )

@st.cache_data
def load_product_forecast():
    return pd.read_csv(
        "product_weekly_forecast.csv",
        parse_dates=["ds"],
        dtype={"ITEM_ID": "string"},
        low_memory=False
    )

@st.cache_data
def load_store_metrics():
    return pd.read_csv(
        "store_model_metrics.csv",
        dtype={"STORE_NUMBER": "string"}
    )

@st.cache_data
def load_product_metrics():
    return pd.read_csv(
        "product_model_metrics.csv",
        dtype={"ITEM_ID": "string"}
    )

overall_df = load_overall()
store_df = load_store_forecast()
product_df = load_product_forecast()
store_metrics = load_store_metrics()
product_metrics = load_product_metrics()


st.sidebar.title("📊 Dashboard Controls")

view = st.sidebar.selectbox(
    "Select View",
    ["Overall", "Store Level", "Product Level", "Model Performance"]
)

chart_type = st.sidebar.radio(
    "Chart Type",
    ["Line Chart", "Bar Chart"]
)


def plot_actual_vs_forecast(df, title):
    if chart_type == "Line Chart":
        fig = px.line(
            df,
            x="ds",
            y=["actual_sales", "forecast_sales"],
            markers=True,
            title=title,
            labels={"value": "Sales (USD)", "ds": "Week"}
        )
    else:
        fig = px.bar(
            df,
            x="ds",
            y=["actual_sales", "forecast_sales"],
            barmode="group",
            title=title,
            labels={"value": "Sales (USD)", "ds": "Week"}
        )
    st.plotly_chart(fig, width="stretch")


def performance_label(mape):
    if pd.isna(mape):
        return "⚪ No Data"
    elif mape <= 30:
        return "🟢 Good"
    elif mape <= 60:
        return "🟡 Medium"
    else:
        return "🔴 Volatile"


if view == "Overall":
    st.title("📈 Overall Sales — Actual vs Forecast")

    plot_actual_vs_forecast(
        overall_df,
        "Overall Weekly Actual vs Forecast Sales"
    )

    st.subheader("📅 Next 12 Weeks Forecast")
    st.dataframe(overall_df.tail(12), width="stretch")

elif view == "Store Level":
    st.title("🏬 Store-Level Sales — Actual vs Forecast")

    store = st.sidebar.selectbox(
        "Select Store",
        sorted(store_df["STORE_NUMBER"].unique())
    )

    df_store = store_df[store_df["STORE_NUMBER"] == store]

    plot_actual_vs_forecast(
        df_store,
        f"Store {store} — Weekly Actual vs Forecast"
    )

    st.subheader("📅 Next 12 Weeks Forecast")
    st.dataframe(df_store.tail(12), width="stretch")


elif view == "Product Level":
    st.title("📦 Product-Level Sales — Actual vs Forecast")

    product = st.sidebar.selectbox(
        "Select Product",
        sorted(product_df["ITEM_ID"].unique())
    )

    df_product = product_df[product_df["ITEM_ID"] == product]

    plot_actual_vs_forecast(
        df_product,
        f"Product {product} — Weekly Actual vs Forecast"
    )

    st.subheader("📅 Next 12 Weeks Forecast")
    st.dataframe(df_product.tail(12), width="stretch")


else:
    st.title("📊 Model Performance & Accuracy")

    
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Average Store MAPE (%)",
            round(store_metrics["MAPE_percent"].mean(), 2)
        )

    with col2:
        st.metric(
            "Average Store RMSE",
            round(store_metrics["RMSE"].mean(), 2)
        )

    
    st.subheader("🏬 Store Accuracy Metrics")

    store_table = store_metrics.copy()
    store_table["Performance"] = store_table["MAPE_percent"].apply(performance_label)

    st.dataframe(
        store_table.sort_values("MAPE_percent"),
        width="stretch"
    )

    
    st.subheader("🏆 Store Rankings")

    best, worst = st.columns(2)

    with best:
        st.markdown("### 🟢 Best Performing Stores")
        st.dataframe(
            store_metrics.sort_values("MAPE_percent").head(10),
            width="stretch"
        )

    with worst:
        st.markdown("### 🔴 Most Volatile Stores")
        st.dataframe(
            store_metrics.sort_values("MAPE_percent", ascending=False).head(10),
            width="stretch"
        )

    
    st.subheader("📦 Product Accuracy Metrics")

    product_table = product_metrics.copy()
    product_table["Performance"] = product_table["MAPE_percent"].apply(performance_label)

    st.dataframe(
        product_table.sort_values("MAPE_percent"),
        width="stretch"
    )
