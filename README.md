# Australian Wildfires: Where and When Are They Worst?

An analysis of satellite fire data for Australia's seven regions from 2005 to 2020, with an interactive dashboard to explore any region and year.

### [Open the live dashboard](https://khuludotaibi.github.io/australia-wildfires-analysis/)

> **Course project** for *Data Visualization with Python: Hands-On Projects*, part of the **IBM Data Analyst Professional Certificate**. I extended the original assignment with statistical tests and my own questions.

**Main findings**

- **Where:** Western Australia and the Northern Territory each account for about 34% of the total fire area. Adding Queensland brings the share to 89%.
- **When:** there is no single Australian fire season. The north peaks from September to November, while Victoria and Tasmania peak between December and April.
- **The exception:** in 2019, New South Wales had about 75,500 km² of fire area, nearly **9 times** its average for the other years. Most of it came in November and December, during the Black Summer fires.

**Tools:** Python, pandas, SciPy, Matplotlib, Seaborn, Folium, Plotly, Dash

## Data

[Historical Wildfires](https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMDeveloperSkillsNetwork-DV0101EN-SkillsNetwork/Data%20Files/Historical_Wildfires.csv), provided by IBM Skills Network and based on [NASA FIRMS](https://www.earthdata.nasa.gov/data/catalog/lancemodis-mcd14dl-6.1nrt) satellite detections. It has 26,406 rows, one per region and day, from January 2005 to October 2020.

Two details shaped the analysis:

- **Days without detected fires have no row.** A daily average would only describe days with fires, so I compared total area instead.
- **2020 stops in October.** I left it out of the yearly comparisons.

## When do fires happen?

![Heatmap of average fire area by month for each region](figures/fire_season.svg)

The peak moves with geography. It comes in September in the Northern Territory, October in Western Australia, November in Queensland, December in New South Wales, and January in Victoria and Tasmania.

![Stacked bar chart of fire area by year and region](figures/area_by_year.svg)

2011 and 2012 were the largest years, driven by the Northern Territory and Western Australia. 2019 was not the largest nationally, but it was unusual because of where the fires were: New South Wales, the most populated state, made up 25% of the total instead of about 3.5% in the other years.

## Do the regions really differ?

Daily rows are not independent, since a fire can burn for many days. I therefore used one value per region and year and ran a Friedman test, with years as blocks.

| Measure | Chi-square (6 df) | p-value | Kendall's W |
|---|---|---|---|
| Yearly fire area | 78.7 | < 0.001 | 0.87 |
| Yearly mean brightness | 85.0 | < 0.001 | 0.94 |

Kendall's W runs from 0 to 1. Values this high mean the regions rank in almost the same order every year, so the differences are consistent and not the result of a few bad seasons.

Fires with higher radiative power also tend to be detected with more confidence (Spearman correlation 0.57). This describes how well the satellite detects fires, not what causes them.

## Dashboard

Choose a region and a year to see the total area, the peak month, and monthly charts of fire area and detected fire pixels.

[![Preview of the dashboard showing New South Wales in 2019](figures/dashboard_preview.svg)](https://khuludotaibi.github.io/australia-wildfires-analysis/)

*Preview for New South Wales in 2019. [Open the live version](https://khuludotaibi.github.io/australia-wildfires-analysis/).*

There are two versions: a web page (`index.html`) that runs in any browser, and the original Python app (`app.py`) built with Dash.

## Run it yourself

1. Install the packages: `pip install -r requirements.txt`
2. Download the dataset from the link above and save it as `data/Historical_Wildfires.csv`.
3. Run the analysis: `python analysis.py`. Charts and an interactive map are saved in `output/`.
4. Start the dashboard: `python app.py`, then open http://127.0.0.1:8050.

## Limitations and next steps

- Fire area is estimated from satellite pixels. Ground that burns for several days is counted each day, so totals measure fire activity and not the exact area burned.
- Small fires and fires hidden by clouds can be missed.
- Regions differ greatly in size, and these figures are not adjusted for it.
- Next: add temperature and rainfall data to study what drives the severe years.

## Author

**Khulud Alotaibi**, Statistics student at King Saud University

[LinkedIn](https://www.linkedin.com/in/khulud-alotaibi-8a75b0350)
