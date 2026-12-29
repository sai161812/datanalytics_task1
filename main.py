import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, time
from math import isfinite
import pytz

data = pd.read_csv("playstoredata.csv")

def clean_installs(value):
    if isinstance(value, str):
        value = value.replace("+", "").replace(",", "")
    return pd.to_numeric(value, errors="coerce")

data["Installs"] = data["Installs"].apply(clean_installs)
# A malformed CSV row can force this entire column to object/string dtype.
data["Reviews"] = pd.to_numeric(data["Reviews"], errors="coerce")

def parse_size(size):
    if not isinstance(size, str):
        return None
    size = size.strip()
    if not size.endswith(("M", "k")):
        return None
    try:
        value = float(size[:-1])
    except ValueError:
        return None
    if not isfinite(value) or value < 0:
        return None
    return value if size.endswith("M") else value / 1024

data["Size_MB"] = data["Size"].apply(parse_size)

data = data.dropna(subset=["Rating"])
data["Last Updated"] = pd.to_datetime(data["Last Updated"], errors="coerce")

qualified_apps = data[
    (data["Rating"] >= 4.0) &
    (data["Size_MB"] >= 10) &
    (data["Last Updated"].dt.month == 1)
]

top_categories = (
    qualified_apps
    .groupby("Category")["Installs"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .index
)

top_apps = qualified_apps[qualified_apps["Category"].isin(top_categories)]

summary = (
    top_apps
    .groupby("Category")
    .agg(
        Average_Rating=("Rating", "mean"),
        Review_Count=("Reviews", "sum")
    )
    .reindex(top_categories)
    .reset_index()
)

chart = go.Figure()
rating_color = "#2166ac"
review_color = "#ad4b07"

chart.add_bar(
    x=summary["Category"],
    y=summary["Average_Rating"],
    yaxis="y",
    offsetgroup="ratings",
    marker_color=rating_color,
    hovertemplate="%{x}<br>Average rating: %{y:.2f} / 5<extra></extra>",
    name="Average Rating"
)

chart.add_bar(
    x=summary["Category"],
    y=summary["Review_Count"],
    yaxis="y2",
    offsetgroup="reviews",
    marker_color=review_color,
    hovertemplate="%{x}<br>Total reviews: %{y:,.0f}<extra></extra>",
    name="Total Reviews"
)

chart.update_layout(
    title="Top 10 App Categories: Rating vs Review Volume",
    xaxis_title="Category",
    yaxis=dict(title="Average rating (out of 5)", range=[0, 5], color=rating_color),
    yaxis2=dict(
        title="Total reviews",
        overlaying="y",
        side="right",
        rangemode="tozero",
        showgrid=False,
        color=review_color
    ),
    legend=dict(orientation="h", y=1.02, yanchor="bottom"),
    barmode="group",
    xaxis_tickangle=-45,
    xaxis_automargin=True
)

ist_zone = pytz.timezone("Asia/Kolkata")
current_ist_time = datetime.now(ist_zone).time()

allowed_start = time(15, 0) 
allowed_end = time(17, 0)  

if allowed_start <= current_ist_time <= allowed_end:
    chart.write_html("app_category_analysis.html")
    print("Chart generated successfully: app_category_analysis.html")
else:
    print("Chart access is restricted to 3:00 PM – 5:00 PM IST.")
