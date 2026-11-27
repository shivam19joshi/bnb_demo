
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Airbnb Market Intelligence",
    page_icon="🏙️",
    layout="wide"
)

# ==========================================
# DARK THEME CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080d1b, #111827, #172554);
    color: white;
}

[data-testid="stSidebar"] {
    background: #111827;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1e293b, #312e81);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #475569;
}

[data-testid="stMetricLabel"] {
    color: #c4b5fd !important;
}

[data-testid="stMetricValue"] {
    color: white !important;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# PLOTLY SETTINGS
# ==========================================

COLORS = [
    "#8b5cf6",
    "#06b6d4",
    "#f472b6",
    "#f59e0b",
    "#34d399",
    "#60a5fa",
    "#fb7185",
    "#a3e635"
]

def style_chart(fig, height=400):

    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.5)",
        font=dict(color="white"),
        title_font=dict(size=18),
        margin=dict(l=20, r=20, t=60, b=40)
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.1)")

    return fig


# ==========================================
# HEADER
# ==========================================

st.title("🏙️ Airbnb Market Intelligence")

st.markdown(
    "### Interactive Airbnb Market Analytics Dashboard"
)

st.caption(
    "Explore pricing, neighbourhoods, hosts and availability."
)

# ==========================================
# CSV UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "📂 Upload Airbnb Dataset",
    type=["csv"]
)

if uploaded_file is None:

    st.info("Please upload your Airbnb_Open_Data.csv file.")

    st.markdown("""
    **Expected columns:**

    - Neighbourhood_group
    - neighbourhood
    - Name
    - Host_Name
    - price
    - availability_365
    - No_of_reviews
    - Room_type
    """)

    st.stop()


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data(file):

    data = pd.read_csv(file, low_memory=False)

    data.columns = data.columns.str.strip()

    numeric_cols = [
        "price",
        "availability_365",
        "No_of_reviews"
    ]

    for col in numeric_cols:
        data[col] = pd.to_numeric(
            data[col].astype(str)
            .str.replace(r"[$,]", "", regex=True),
            errors="coerce"
        )

    if "last_review_year" not in data.columns:

        if "last_review" in data.columns:
            data["last_review_year"] = pd.to_datetime(
                data["last_review"],
                errors="coerce"
            ).dt.year

        else:
            data["last_review_year"] = np.nan

    return data


try:

    df = load_data(uploaded_file)

except Exception as e:

    st.error(f"Error loading dataset: {e}")
    st.stop()


# ==========================================
# VALIDATE DATA
# ==========================================

required_columns = [
    "Neighbourhood_group",
    "neighbourhood",
    "Name",
    "Host_Name",
    "price",
    "availability_365",
    "No_of_reviews",
    "Room_type"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:

    st.error(f"Missing columns: {missing}")
    st.stop()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🎛️ Dashboard Filters")

cities = sorted(
    df["Neighbourhood_group"].dropna().unique()
)

city = st.sidebar.selectbox(
    "Select City",
    cities
)

ng = df[
    df["Neighbourhood_group"] == city
].copy()

room_types = sorted(
    ng["Room_type"].dropna().unique()
)

selected_rooms = st.sidebar.multiselect(
    "Select Room Type",
    room_types,
    default=room_types
)

ng = ng[
    ng["Room_type"].isin(selected_rooms)
]

# Price filter

valid_prices = ng["price"].dropna()

if not valid_prices.empty:

    min_price = float(valid_prices.min())
    max_price = float(valid_prices.max())

    if min_price < max_price:

        price_range = st.sidebar.slider(
            "Price Range",
            min_value=min_price,
            max_value=max_price,
            value=(min_price, max_price)
        )

        ng = ng[
            ng["price"].between(
                price_range[0],
                price_range[1]
            ) | ng["price"].isna()
        ]


if ng.empty:

    st.warning("No data available for selected filters.")
    st.stop()


# ==========================================
# MARKET OVERVIEW
# ==========================================

st.subheader("📊 Airbnb Market Overview")

tl = ng["Name"].nunique()
th = ng["Host_Name"].nunique()
ap = ng["price"].mean()
aa = ng["availability_365"].mean()
nr = ng["No_of_reviews"].sum()

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("🏠 Total Listings", f"{tl:,}")
c2.metric("👤 Total Hosts", f"{th:,}")

c3.metric(
    "💰 Average Price",
    f"${ap:,.2f}" if pd.notna(ap) else "N/A"
)

c4.metric(
    "📅 Avg Availability",
    f"{aa:,.1f} Days" if pd.notna(aa) else "N/A"
)

c5.metric(
    "⭐ Total Reviews",
    f"{nr:,.0f}" if pd.notna(nr) else "N/A"
)


st.divider()


# ==========================================
# TOP 10 NEIGHBOURHOODS BY PRICE
# ==========================================

st.subheader("💎 Neighbourhood Analysis")

col1, col2 = st.columns(2)

with col1:

    st.markdown("#### Top 10 by Average Price")

    tnp = (
        ng.groupby("neighbourhood")["price"]
        .mean()
        .reset_index()
        .nlargest(10, "price")
        .sort_values("price")
    )

    fig = px.bar(
        tnp,
        x="price",
        y="neighbourhood",
        orientation="h",
        color="price",
        color_continuous_scale="Sunset",
        title="Most Expensive Neighbourhoods"
    )

    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# ==========================================
# TOP 10 NEIGHBOURHOODS BY LISTINGS
# ==========================================

with col2:

    st.markdown("#### Top 10 by Listings")

    tna = (
        ng["neighbourhood"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    tna.columns = ["neighbourhood", "listings"]

    fig = px.bar(
        tna.sort_values("listings"),
        x="listings",
        y="neighbourhood",
        orientation="h",
        color="listings",
        color_continuous_scale="Teal",
        title="Neighbourhood Listing Count"
    )

    fig.update_layout(coloraxis_showscale=False)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# ==========================================
# PRICE DISTRIBUTION
# ==========================================

st.divider()

st.subheader("💰 Pricing & Room Type Analysis")

col1, col2 = st.columns(2)

with col1:

    st.markdown("#### Airbnb Price Distribution")

    fig = px.histogram(
        ng.dropna(subset=["price"]),
        x="price",
        nbins=40,
        marginal="box",
        color_discrete_sequence=["#8b5cf6"],
        title="Distribution of Listing Prices"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# ==========================================
# ROOM TYPE DISTRIBUTION
# ==========================================

with col2:

    st.markdown("#### Listings by Room Type")

    rc = ng["Room_type"].value_counts().reset_index()

    rc.columns = ["Room_type", "count"]

    fig = px.pie(
        rc,
        names="Room_type",
        values="count",
        hole=0.55,
        color_discrete_sequence=COLORS,
        title="Room Type Distribution"
    )

    fig.update_traces(
        textinfo="label+percent",
        marker=dict(
            line=dict(color="#111827", width=3)
        )
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# ==========================================
# AVAILABILITY OVER TIME
# ==========================================

st.divider()

st.subheader("📈 Availability Trends")

year_data = (
    ng.dropna(
        subset=["last_review_year", "availability_365"]
    )
    .groupby("last_review_year")
    ["availability_365"]
    .mean()
    .reset_index()
)

if not year_data.empty:

    fig = px.line(
        year_data,
        x="last_review_year",
        y="availability_365",
        markers=True,
        line_shape="spline",
        color_discrete_sequence=["#22d3ee"],
        title="Average Availability by Last Review Year"
    )

    fig.update_traces(
        line=dict(width=4),
        marker=dict(size=10, color="#f472b6")
    )

    st.plotly_chart(
        style_chart(fig, 450),
        use_container_width=True
    )

else:

    st.info("No availability trend data available.")


# ==========================================
# DATA EXPLORER
# ==========================================

st.divider()

st.subheader("🔍 Airbnb Data Explorer")

search = st.text_input(
    "Search Listing or Neighbourhood"
)

view = ng.copy()

if search:

    mask = (
        view["Name"].fillna("").str.contains(
            search,
            case=False,
            regex=False
        )
        |
        view["neighbourhood"].fillna("").str.contains(
            search,
            case=False,
            regex=False
        )
    )

    view = view[mask]


st.dataframe(
    view,
    use_container_width=True,
    height=400
)


# ==========================================
# DOWNLOAD FILTERED DATA
# ==========================================

csv = view.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=csv,
    file_name="airbnb_filtered_data.csv",
    mime="text/csv"
)


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    "### 🏙️ Airbnb Market Intelligence"
)

st.caption(
    "Built with Python | Pandas | Streamlit | Plotly"
)
