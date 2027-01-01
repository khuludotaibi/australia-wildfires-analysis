"""Australian wildfires, 2005-2020: where and when are they worst?

Reads data/Historical_Wildfires.csv, prints the key numbers,
and saves charts and an interactive map to the output folder.
"""
from pathlib import Path

import folium
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats

OUT = Path("output")
OUT.mkdir(exist_ok=True)

REGIONS = {
    "NSW": ("New South Wales", -31.88, 147.29),
    "NT": ("Northern Territory", -19.49, 132.55),
    "QL": ("Queensland", -22.16, 144.58),
    "SA": ("South Australia", -30.53, 135.63),
    "TA": ("Tasmania", -42.04, 146.64),
    "VI": ("Victoria", -36.60, 144.68),
    "WA": ("Western Australia", -25.23, 121.02),
}


def save(name):
    plt.tight_layout()
    plt.savefig(OUT / name, dpi=150)
    plt.close()


def friedman(table, label):
    """Compare regions, using years as blocks. W runs from 0 to 1."""
    stat, p = stats.friedmanchisquare(*[table[c] for c in table])
    w = stat / (len(table) * (table.shape[1] - 1))
    print(f"{label}: chi2 = {stat:.1f}, p = {p:.1e}, Kendall's W = {w:.2f}")


# ---- 1. Load and prepare ----
df = pd.read_csv("data/Historical_Wildfires.csv")
df["Date"] = pd.to_datetime(df["Date"], format="%m/%d/%Y")
df["Year"] = df["Date"].dt.year
df["Month"] = df["Date"].dt.month
df["Region"] = df["Region"].map(lambda code: REGIONS[code][0])
print(f"{len(df):,} rows, {df['Date'].min():%Y-%m-%d} to {df['Date'].max():%Y-%m-%d}")

# A day without detected fires has no row, so totals are used instead of
# daily means, and a missing month counts as zero.
monthly = (
    df.groupby(["Year", "Month", "Region"])["Estimated_fire_area"].sum()
    .unstack(fill_value=0)
)
full = df[df["Year"] <= 2019]  # 2020 stops in October

# ---- 2. When: by year and by month ----
yearly = full.groupby(["Year", "Region"])["Estimated_fire_area"].sum().unstack()
print("\nTotal area by year (km2):\n", yearly.sum(axis=1).round(0).to_string())
yearly.plot(kind="bar", stacked=True, figsize=(11, 6), colormap="tab10")
plt.ylabel("Estimated fire area (km²)")
plt.title("Fire area by year and region")
plt.legend(title="Region", bbox_to_anchor=(1, 1))
save("area_by_year.png")

season = monthly.groupby("Month").mean()
print("\nAverage area by calendar month (km2):\n", season.round(0).to_string())
plt.figure(figsize=(10, 5))
sns.heatmap((season / season.max()).T, cmap="YlOrRd",
            cbar_kws={"label": "Share of region's peak month"})
plt.title("Fire season by region")
save("fire_season.png")

# ---- 3. Where: compare regions ----
share = df.groupby("Region")["Estimated_fire_area"].sum().sort_values()
print("\nShare of total area (%):\n", (share / share.sum() * 100).round(1).to_string())
share.plot(kind="barh", figsize=(9, 5), color="firebrick")
plt.xlabel("Estimated fire area (km²)")
plt.title("Total fire area by region, 2005-2020")
save("area_by_region.png")

# Daily rows are not independent, so the tests use one value per year
print("\nFriedman tests across regions, 2005-2019")
friedman(yearly, "Yearly fire area")
brightness = (
    full.groupby(["Year", "Region"])["Mean_estimated_fire_brightness"].mean().unstack()
)
friedman(brightness, "Yearly mean brightness")

# ---- 4. Intensity ----
rho = df["Mean_estimated_fire_radiative_power"].corr(
    df["Mean_confidence"], method="spearman")
print(f"\nRadiative power vs confidence: Spearman rho = {rho:.2f}")
plt.figure(figsize=(9, 5))
sns.histplot(df, x="Mean_estimated_fire_brightness", hue="Region",
             element="step", stat="density", common_norm=False, fill=False)
plt.xlabel("Mean fire brightness (Kelvin)")
plt.title("Fire brightness by region")
save("brightness.png")

# ---- 5. Map ----
fire_map = folium.Map(location=[-27, 134], zoom_start=4)
for name, lat, lon in REGIONS.values():
    folium.CircleMarker(
        [lat, lon], radius=5 + 35 * (share[name] / share.max()) ** 0.5,
        color="firebrick", fill=True, fill_opacity=0.5,
        tooltip=f"{name}: {share[name]:,.0f} km²",
    ).add_to(fire_map)
fire_map.save(OUT / "fire_map.html")
