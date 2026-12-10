"""Executive BI Dashboard - Streamlit app (Superstore sales)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "superstore_sales.csv"
PALETTE = ["#4F8BF9", "#2EC4B6", "#FF9F1C", "#E71D36", "#9B5DE5", "#8AC926"]
TARGET_SHIP_DAYS = 4.0


# ------------------------------------------------------------------ Data
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip().lower().replace("-", "_").replace(" ", "_") for c in df.columns]
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d/%m/%Y")
    df["ship_date"] = pd.to_datetime(df["ship_date"], format="%d/%m/%Y")
    df = df.drop_duplicates(subset=[c for c in df.columns if c != "row_id"])
    df["postal_code"] = df["postal_code"].fillna(0).astype(int).astype(str).str.zfill(5)
    df["ship_days"] = (df["ship_date"] - df["order_date"]).dt.days
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


def money(x: float) -> str:
    if abs(x) >= 1_000_000:
        return f"${x / 1_000_000:,.2f}M"
    if abs(x) >= 1_000:
        return f"${x / 1_000:,.1f}K"
    return f"${x:,.0f}"


def pct_delta(cur: float, old: float):
    if old and old > 0:
        return f"{(cur - old) / old * 100:+.1f}% vs prev. period"
    return None


def style(fig, height=380):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        legend_title_text="",
    )
    return fig


df = load_data(DATA_PATH)

# --------------------------------------------------------------- Sidebar
st.sidebar.title("🔎 Filters")

min_d, max_d = df["order_date"].min().date(), df["order_date"].max().date()
default_start = max(min_d, (pd.Timestamp(max_d) - pd.Timedelta(days=364)).date())
date_range = st.sidebar.date_input(
    "Order date range",
    value=(default_start, max_d),
    min_value=min_d,
    max_value=max_d,
)


def multi(label: str, col: str):
    options = sorted(df[col].unique())
    return st.sidebar.multiselect(label, options, default=options)


regions = multi("Region", "region")
categories = multi("Category", "category")
segments = multi("Customer segment", "segment")
ship_modes = multi("Ship mode", "ship_mode")

if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start, end = date_range
else:
    start, end = default_start, max_d


def apply_filters(frame: pd.DataFrame, d0, d1) -> pd.DataFrame:
    return frame[
        frame["order_date"].between(pd.Timestamp(d0), pd.Timestamp(d1))
        & frame["region"].isin(regions)
        & frame["category"].isin(categories)
        & frame["segment"].isin(segments)
        & frame["ship_mode"].isin(ship_modes)
    ]


fdf = apply_filters(df, start, end)

st.title("📊 Executive BI Dashboard")
st.caption(f"Superstore sales performance · {start:%d %b %Y} → {end:%d %b %Y}")

# Empty-state handling
if fdf.empty:
    st.warning("No data matches the current filters. Please widen your selection.")
    st.stop()

# Previous period of equal length (for deltas)
period_len = (pd.Timestamp(end) - pd.Timestamp(start)).days + 1
prev_start = pd.Timestamp(start) - pd.Timedelta(days=period_len)
prev_end = pd.Timestamp(start) - pd.Timedelta(days=1)
prev = apply_filters(df, prev_start, prev_end)

# ------------------------------------------------------------------ KPIs
sales = fdf["sales"].sum()
orders = fdf["order_id"].nunique()
aov = sales / orders
customers = fdf["customer_id"].nunique()
ship_days = fdf["ship_days"].mean()

p_sales = prev["sales"].sum()
p_orders = prev["order_id"].nunique()
p_aov = p_sales / p_orders if p_orders else 0
p_customers = prev["customer_id"].nunique()
p_ship = prev["ship_days"].mean() if len(prev) else None

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", money(sales), pct_delta(sales, p_sales))
k2.metric("Orders", f"{orders:,}", pct_delta(orders, p_orders))
k3.metric("Avg Order Value", money(aov), pct_delta(aov, p_aov))
k4.metric("Active Customers", f"{customers:,}", pct_delta(customers, p_customers))
k5.metric(
    "Avg Shipping Days",
    f"{ship_days:.2f}",
    f"{ship_days - TARGET_SHIP_DAYS:+.2f} days vs {TARGET_SHIP_DAYS:.0f}-day target",
    delta_color="inverse",
)

st.divider()

# --------------------------------------------------------------- Insight
reg_sales = fdf.groupby("region")["sales"].sum()
top_region = reg_sales.idxmax()
sub_sales = fdf.groupby("sub_category")["sales"].sum()
top_sub = sub_sales.idxmax()
state_sales = fdf.groupby("state")["sales"].sum().sort_values(ascending=False)
top3_share = state_sales.head(3).sum() / sales

parts = []
growth = pct_delta(sales, p_sales)
if growth:
    parts.append(f"Sales reached **{money(sales)}** ({growth.replace(' vs prev. period', '')} vs the previous period).")
else:
    parts.append(f"Sales reached **{money(sales)}**.")
parts.append(
    f"**{top_region}** is the top region ({reg_sales.max() / sales:.0%} of sales) and "
    f"**{top_sub}** is the best-selling sub-category ({sub_sales.max() / sales:.0%})."
)
parts.append(
    f"The top 3 states ({', '.join(state_sales.head(3).index)}) generate **{top3_share:.0%}** of revenue."
)
p_reg = prev.groupby("region")["sales"].sum()
reg_growth = ((reg_sales - p_reg) / p_reg).dropna()
reg_growth = reg_growth[p_reg.reindex(reg_growth.index) > 0]
if len(reg_growth) >= 2:
    worst, best = reg_growth.idxmin(), reg_growth.idxmax()
    parts.append(
        f"Growth is strongest in **{best}** ({reg_growth.max():+.0%}) and weakest in "
        f"**{worst}** ({reg_growth.min():+.0%})."
    )
st.info("💡 **Automated Insight:** " + " ".join(parts))

# ---------------------------------------------------------------- Charts
c1, c2 = st.columns(2)

with c1:
    st.subheader("Monthly Sales Trend")
    trend = fdf.groupby("month", as_index=False)["sales"].sum().sort_values("month")
    trend["3-month avg"] = trend["sales"].rolling(3, min_periods=1).mean()
    trend = trend.rename(columns={"sales": "Monthly sales"})
    fig = px.line(
        trend, x="month", y=["Monthly sales", "3-month avg"], markers=True,
        color_discrete_sequence=PALETTE, labels={"value": "Sales (USD)", "month": ""},
    )
    fig.update_layout(hovermode="x unified", legend=dict(orientation="h", y=1.12))
    st.plotly_chart(style(fig), width="stretch")

with c2:
    st.subheader("Sales by Region & Category")
    comp = fdf.groupby(["region", "category"], as_index=False)["sales"].sum()
    fig = px.bar(
        comp, x="region", y="sales", color="category", barmode="group",
        color_discrete_sequence=PALETTE, labels={"sales": "Sales (USD)", "region": ""},
    )
    st.plotly_chart(style(fig), width="stretch")

c3, c4 = st.columns(2)

with c3:
    st.subheader("Volume vs Ticket Size (by sub-category)")
    rel = fdf.groupby(["category", "sub_category"], as_index=False).agg(
        lines=("order_id", "size"), avg_sale=("sales", "mean"), sales=("sales", "sum")
    )
    fig = px.scatter(
        rel, x="lines", y="avg_sale", size="sales", color="category",
        hover_name="sub_category", log_y=True, color_discrete_sequence=PALETTE,
        labels={"lines": "Order lines (volume)", "avg_sale": "Avg sale per line (USD, log scale)"},
    )
    st.plotly_chart(style(fig), width="stretch")

with c4:
    st.subheader("Drill-down: Category → Sub-category → Region")
    fig = px.sunburst(
        fdf, path=["category", "sub_category", "region"], values="sales",
        color_discrete_sequence=PALETTE,
    )
    st.plotly_chart(style(fig), width="stretch")

c5, c6 = st.columns(2)

with c5:
    st.subheader("Top 10 States by Sales")
    top_states = state_sales.head(10).reset_index().sort_values("sales")
    fig = px.bar(
        top_states, x="sales", y="state", orientation="h",
        color_discrete_sequence=[PALETTE[0]], labels={"sales": "Sales (USD)", "state": ""},
    )
    st.plotly_chart(style(fig), width="stretch")

with c6:
    st.subheader("Sales by Ship Mode")
    ship = fdf.groupby("ship_mode", as_index=False).agg(sales=("sales", "sum"), days=("ship_days", "mean"))
    fig = px.pie(
        ship, names="ship_mode", values="sales", hole=0.5,
        color_discrete_sequence=PALETTE, hover_data={"days": ":.1f"},
    )
    st.plotly_chart(style(fig), width="stretch")

# -------------------------------------------------------------- Download
st.divider()
export = fdf.drop(columns=["month"]).copy()
export["order_date"] = export["order_date"].dt.strftime("%Y-%m-%d")
export["ship_date"] = export["ship_date"].dt.strftime("%Y-%m-%d")
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=export.to_csv(index=False).encode("utf-8"),
    file_name="filtered_sales.csv",
    mime="text/csv",
)
with st.expander("Preview filtered data"):
    st.dataframe(export.head(200), width="stretch")
