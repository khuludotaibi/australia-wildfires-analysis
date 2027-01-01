"""Interactive dashboard: pick a region and a year, see the fire season."""
import calendar

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

NAMES = {
    "NSW": "New South Wales", "NT": "Northern Territory", "QL": "Queensland",
    "SA": "South Australia", "TA": "Tasmania", "VI": "Victoria",
    "WA": "Western Australia",
}

df = pd.read_csv("data/Historical_Wildfires.csv")
df["Date"] = pd.to_datetime(df["Date"], format="%m/%d/%Y")
df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month

app = Dash(__name__, title="Australian wildfires")
app.layout = html.Div(
    style={"maxWidth": 1100, "margin": "auto", "fontFamily": "Arial"},
    children=[
        html.H1("Australian Wildfires Dashboard"),
        html.Label("Region"),
        dcc.RadioItems(id="region", options=NAMES, value="NSW", inline=True,
                       labelStyle={"marginRight": 16}),
        html.Label("Year", style={"display": "block", "marginTop": 12}),
        dcc.Dropdown(id="year", options=sorted(df["Year"].unique().tolist()),
                     value=2019, clearable=False, style={"width": 200}),
        html.H3(id="summary"),
        dcc.Graph(id="area-chart"),
        dcc.Graph(id="count-chart"),
    ],
)


@app.callback(
    Output("summary", "children"),
    Output("area-chart", "figure"),
    Output("count-chart", "figure"),
    Input("region", "value"),
    Input("year", "value"),
)
def update(region, year):
    data = df[(df["Region"] == region) & (df["Year"] == year)]
    last_month = df.loc[df["Year"] == year, "Month"].max()
    monthly = (
        data.groupby("Month")[["Estimated_fire_area", "Count"]].sum()
        .reindex(range(1, last_month + 1), fill_value=0)
    )
    monthly.index = [calendar.month_abbr[m] for m in monthly.index]
    total, peak = monthly["Estimated_fire_area"].sum(), monthly["Estimated_fire_area"].idxmax()
    summary = f"{NAMES[region]}, {year}: {total:,.0f} km² in total, peak month {peak}"

    area = px.bar(monthly, y="Estimated_fire_area", title="Fire area by month",
                  labels={"index": "", "Estimated_fire_area": "km²"},
                  color_discrete_sequence=["firebrick"])
    count = px.line(monthly, y="Count", markers=True,
                    title="Fire pixels detected by satellite, by month",
                    labels={"index": "", "Count": "Pixels"},
                    color_discrete_sequence=["darkorange"])
    return summary, area, count


if __name__ == "__main__":
    app.run(debug=False)
