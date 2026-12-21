# Santander Cycles Demand Analysis (London, March–May 2026)

A business intelligence project analysing when and where Londoners use Santander Cycles, and grouping docking stations by demand to support bike rebalancing.

**Tools:** Python (pandas) · Tableau · WEKA (k-means clustering)

> Independent student project (CST3340 Business Intelligence, Middlesex University). Not affiliated with or endorsed by Transport for London or Santander.

---

## Business problem

Bikes and empty docks are often not where riders need them, so bikes have to be moved between stations by van. This project asks four questions:

1. **When** does demand peak (month, day of the week, hour)?
2. **Where** are the busiest stations, and which gain or lose bikes?
3. **How** do e-bikes differ from classic bikes?
4. **Can stations be grouped** into types that need different rebalancing plans?

## Data

- **Source:** TfL cycle hire journey data, 1 March – 31 May 2026 (files 439–444 from [cycling.data.tfl.gov.uk](https://cycling.data.tfl.gov.uk/)), about 2.4 million journeys with 11 columns.
- **Sampling:** a simple random sample of 25,000 journeys (pandas, `random_state=42`), checked against the full data:

| Measure | Full data | Sample |
|---|---|---|
| Weekend share | 24.5% | 24.9% |
| E-bike share | 19.3% | 19.3% |
| Journeys starting at 17:00 | 10.1% | 10.0% |
| Median duration | 13.3 min | 13.1 min |

- **Cleaning:** removed 195 false starts (under 1 minute, same start and end station) and 17 journeys over 24 hours, leaving **24,788 journeys**.
- **Station features for clustering:** 803 stations, each with average departures per day for weekdays, weekends, the weekday morning peak (07:00–09:59) and the weekday evening peak (16:00–18:59).

## Visual analysis (Tableau)

![Dashboard 1 – demand over time](images/dashboard_1_demand_over_time.png)

![Dashboard 2 – station demand](images/dashboard_2_station_demand.png)

**Key findings**

- Demand grew **16.4%** from March to May.
- Weekdays peak at **08:00 and 17:00**; together the two peak windows hold almost half of all hires. Weekends peak around **14:00**.
- Tuesday to Thursday are the busiest days; Sunday is the quietest.
- **Hyde Park Corner** is the busiest station. Waterloo Station 3 sends out more bikes than it receives, while Hop Exchange gains bikes.
- Busy stations behave differently: Waterloo Station 3 is mainly a weekday station, while Hyde Park Corner is busier at weekends.
- E-bikes are about **19%** of hires, rising slightly each month, and are used for longer trips (median 15.3 vs 12.7 minutes).

## Clustering (WEKA k-means)

Three iterations, each changing the attributes based on the previous result (k = 2, seed 10, 66% train / 34% test split):

| Iteration | Attributes | SSE (train) | Smaller cluster: train / test | Reason for the next change |
|---|---|---|---|---|
| 1 | All four | 14.13 | 16.6% / 19.0% | Weekday total already contains the morning and evening trips |
| 2 | Without weekday total | 10.63 | 17.4% / 19.0% | Morning demand barely separated the clusters |
| 3 (final) | Weekend + weekday evening | 8.55 | 17.6% / 19.3% | Simplest model with clear, stable clusters |

![WEKA cluster plot](images/weka_cluster_plot.png)

**Result:** 149 high-demand **hub** stations (19%) and 654 quieter **local** stations. Hubs have about twice the weekend demand and four times the weekday evening demand. One limitation: morning-heavy stations such as Waterloo Station 3 fall into the local group, because the final model does not use morning demand.

Full WEKA outputs are in [`weka/`](weka/).

## Recommendations

- Prioritise rebalancing at the hub stations, stocking them with bikes before the evening peak.
- Plan separate weekday and weekend schedules, with fewer vans on Sundays and bank holidays.
- Monitor e-bike charging capacity as their share grows.
- Keep a minimum service at quieter stations, and review morning-heavy stations separately.

**Limitations:** three spring months only, sampled data, and no weather or event data. Next steps would be a full year of data, weather data and testing other values of k.

## Repository contents

```
data/      cleaned 24,788-journey sample and the station feature files
scripts/   sample_and_clean.py – rebuilds the sample and features from the TfL files
tableau/   packaged Tableau workbook (.twbx) with both dashboards
weka/      WEKA outputs for the three clustering iterations
images/    dashboards, key charts and the cluster plot
```

To reproduce: download files 439–444 into a `raw/` folder, then run `python scripts/sample_and_clean.py` (requires pandas).

## Acknowledgements

Powered by TfL Open Data. Contains data from Transport for London, used under the [TfL transport data licence](https://tfl.gov.uk/corporate/terms-and-conditions/transport-data-service).

AI tools (ChatGPT and Claude) assisted with the Python code and with drafting; the analysis was carried out in Tableau and WEKA.
