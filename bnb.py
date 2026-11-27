        st.plotly_chart(chart_layout(fig), use_container_width=True)
    else:
        st.info("No valid price data for this chart.")

with right:
    st.markdown("#### 🏘️ Top 10 neighbourhoods by listings")
    if not listings_by_neighbourhood.empty:
        fig = px.bar(
            listings_by_neighbourhood, x="listings", y="neighbourhood",
            orientation="h", color="listings", color_continuous_scale="Teal",
            labels={"listings": "Number of listings", "neighbourhood": "Neighbourhood"},
            text="listings"
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    else:
        st.info("No neighbourhood data available.")

left, right = st.columns(2)
with left:
    st.markdown("#### 💸 Listing price distribution")
    prices = filtered.dropna(subset=["price"])
    if not prices.empty:
        fig = px.histogram(
            prices, x="price", nbins=40, marginal="box",
            color_discrete_sequence=["#8b5cf6"],
            labels={"price": "Listing price"},
            opacity=0.88
        )
        fig.update_traces(marker_line_color="#c4b5fd", marker_line_width=0.5)
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    else:
        st.info("No valid price data available.")

with right:
    st.markdown("#### 🛏️ Listings by room type")
    room_counts = (
        filtered["Room_type"].dropna().value_counts()
        .rename_axis("room_type").reset_index(name="listings")
    )
    if not room_counts.empty:
        fig = px.pie(
            room_counts, names="room_type", values="listings",
            hole=0.56, color="room_type",
            color_discrete_sequence=PALETTE
        )
        fig.update_traces(
            textposition="inside",
            textinfo="label+percent",
            marker=dict(line=dict(color="#0b1220", width=3)),
            pull=[0.035] * len(room_counts)
        )
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    else:
        st.info("No room-type data available.")

st.divider()
st.subheader("📈 Availability and review trends")

year_data = (
    filtered.dropna(subset=["last_review_year", "availability_365"])
    .groupby("last_review_year", as_index=False)
    .agg(
        average_availability=("availability_365", "mean"),
        listing_count=("availability_365", "size")
    )
    .sort_values("last_review_year")
)

if not year_data.empty:
    fig = px.line(
        year_data, x="last_review_year", y="average_availability",
        markers=True, line_shape="spline",
        color_discrete_sequence=["#22d3ee"],
        hover_data={"listing_count": True, "average_availability": ":,.1f"},
        labels={
            "last_review_year": "Last review year",
            "average_availability": "Average availability (days)",
            "listing_count": "Listings"
        }
    )
    fig.update_traces(
        line=dict(width=4),
        marker=dict(size=10, color="#f472b6", line=dict(width=2, color="#f8fafc"))
    )
    st.plotly_chart(chart_layout(fig, height=420), use_container_width=True)
else:
    st.info("No usable last-review-year and availability data found.")

# ---------------------------- DATA EXPLORER ----------------------------
with st.expander("🔎 Explore filtered data", expanded=False):
    search_text = st.text_input("Search listing name or neighbourhood")
    view_df = filtered.copy()
    if search_text:
        mask = (
            view_df["Name"].fillna("").str.contains(search_text, case=False, regex=False)
            | view_df["neighbourhood"].fillna("").str.contains(search_text, case=False, regex=False)
        )
        view_df = view_df[mask]

    display_cols = [
        c for c in [
            "Name", "Host_Name", "Neighbourhood_group", "neighbourhood",
            "Room_type", "price", "availability_365", "No_of_reviews",
            "last_review_year"
        ] if c in view_df.columns
    ]
    st.dataframe(
        view_df[display_cols],
        use_container_width=True,
        height=360,
        hide_index=True
    )
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=view_df.to_csv(index=False).encode("utf-8"),
        file_name=f"airbnb_{selected_city.lower().replace(' ', '_')}_filtered.csv",
        mime="text/csv"
    )

st.caption("Airbnb Market Intelligence • Built with Streamlit, Plotly and Pandas")

