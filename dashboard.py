from pathlib import Path
import altair as alt
import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data/bike_sharing.duckdb"
st.set_page_config(page_title="Bike sharing", layout="wide")
st.title("Bike sharing in Washington, DC")

if not DB.exists() or not (ROOT / "data/build.ok").exists():
    st.info("Run `python scripts/run_pipeline.py` before opening the dashboard.")
    st.stop()

with duckdb.connect(str(DB), read_only=True) as con:
    source = con.execute("select dataset from raw.load_info").fetchone()[0]
    daily = con.execute("select * from analytics.mart_daily_rentals order by rental_date").df()
    hourly = con.execute("select * from analytics.mart_hourly_patterns").df()
    weather = con.execute("select * from analytics.mart_weather_rentals").df()

st.caption(source)
if source == "Synthetic fixture":
    st.warning("This is synthetic test data, not the public dataset.")
for frame in (daily, hourly, weather):
    frame["rental_date"] = pd.to_datetime(frame["rental_date"])
start, end = daily.rental_date.min().date(), daily.rental_date.max().date()
dates = st.sidebar.date_input("Date range", (start, end), min_value=start, max_value=end)
if len(dates) != 2:
    st.info("Choose a start and end date.")
    st.stop()

def filtered(frame):
    return frame[frame.rental_date.between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]

daily, hourly, weather = map(filtered, (daily, hourly, weather))
if daily.empty:
    st.info("No observations in this date range.")
    st.stop()
total = int(daily.total_rentals.sum())
registered = int(daily.registered_rentals.sum())
a, b, c, d = st.columns(4)
a.metric("Rentals", f"{total:,}")
b.metric("Average per observed day", f"{daily.total_rentals.mean():,.0f}")
c.metric("Registered rental share", f"{registered / total:.1%}" if total else "—")
d.metric("Observed hours", f"{daily.observed_hours.sum():,}")

st.subheader("Rentals by day")
trend = alt.Chart(daily).mark_line(color="#176b87").encode(
    x=alt.X("rental_date:T", title="Date"),
    y=alt.Y("total_rentals:Q", title="Rentals"),
    tooltip=[alt.Tooltip("rental_date:T", title="Date", format="%Y-%m-%d"), "total_rentals:Q"]
).properties(height=260)
st.altair_chart(trend, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Average rentals by hour")
    profile = hourly.groupby(["rental_hour", "is_working_day"], as_index=False)[["total_rentals", "observed_hours"]].sum()
    profile["average_rentals"] = profile.total_rentals / profile.observed_hours
    profile["day_type"] = profile.is_working_day.map({True: "Working day", False: "Non-working day"})
    chart = alt.Chart(profile).mark_line(point=True).encode(
        x=alt.X("rental_hour:Q", title="Hour of day", scale=alt.Scale(domain=[0, 23])),
        y=alt.Y("average_rentals:Q", title="Rentals per observed hour"),
        color=alt.Color("day_type:N", title="Day type"),
        tooltip=["rental_hour:Q", "day_type:N", alt.Tooltip("average_rentals:Q", format=".1f"), "observed_hours:Q"]
    ).properties(height=270)
    st.altair_chart(chart, use_container_width=True)
with right:
    st.subheader("Average rentals by weather")
    conditions = weather.groupby("weather", as_index=False)[["total_rentals", "observed_hours"]].sum()
    conditions["average_rentals"] = conditions.total_rentals / conditions.observed_hours
    chart = alt.Chart(conditions).mark_bar(color="#176b87").encode(
        y=alt.Y("weather:N", sort="-x", title=None),
        x=alt.X("average_rentals:Q", title="Rentals per observed hour"),
        tooltip=["weather:N", alt.Tooltip("average_rentals:Q", format=".1f"), "observed_hours:Q"]
    ).properties(height=270)
    st.altair_chart(chart, use_container_width=True)
st.caption("Missing hours are not assumed to be zero. Weather comparisons are descriptive, not causal.")
st.subheader("Daily data")
st.dataframe(daily, hide_index=True, use_container_width=True)
st.download_button("Download daily data", daily.to_csv(index=False), "daily_rentals.csv", "text/csv")
