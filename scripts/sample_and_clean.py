"""
Santander Cycles demand analysis - data preparation
---------------------------------------------------
1. Combines the six TfL journey files for 1 March - 31 May 2026
2. Draws a simple random sample of 25,000 journeys (seed 42)
3. Cleans the sample (false starts and over-24-hour journeys)
4. Builds the station-level features used for k-means clustering in WEKA

Download the six files (439-444) from https://cycling.data.tfl.gov.uk/
(folder "usage-stats") into a folder called raw/ next to this script.

Powered by TfL Open Data.
"""
from pathlib import Path
import pandas as pd

RAW = Path("raw")
OUT = Path("data")
OUT.mkdir(exist_ok=True)

FILES = [
    "439JourneyDataExtract01Mar2026-15Mar2026.csv",
    "440JourneyDataExtract15Mar2026-31Mar2026.csv",
    "441JourneyDataExtract01Apr2026-15Apr2026.csv",
    "442JourneyDataExtract16Apr2026-30Apr2026.csv",
    "443JourneyDataExtract01May2026-16May2026.csv",
    "444JourneyDataExtract17May2026-31May2026.csv",
]

# 1. Combine and keep the study period
data = pd.concat([pd.read_csv(RAW / f) for f in FILES])
data["Start date"] = pd.to_datetime(data["Start date"])
data = data[(data["Start date"] >= "2026-03-01") & (data["Start date"] < "2026-06-01")]
print(f"Journeys in study period: {len(data):,}")

# 2. Simple random sample (fixed seed so it can be reproduced)
sample = data.sample(n=25000, random_state=42)

# 3. Cleaning
minutes = sample["Total duration (ms)"] / 60000
same_station = sample["Start station number"] == sample["End station number"]
false_start = (minutes < 1) & same_station
too_long = minutes > 1440
clean = sample[~false_start & ~too_long]
print(f"Removed {false_start.sum()} false starts and {too_long.sum()} journeys over 24 hours")
print(f"Clean journeys: {len(clean):,}")
clean.to_csv(OUT / "SantanderCycles_Sample_clean.csv", index=False)

# 4. Station-level features (average departures per day)
WEEKDAYS, WEEKEND_DAYS = 65, 27            # days in 1 Mar - 31 May 2026
c = clean.copy()
c["weekday"] = c["Start date"].dt.dayofweek < 5
c["hour"] = c["Start date"].dt.hour
g = c.groupby(["Start station number", "Start station"])
features = pd.DataFrame({
    "Avg_Weekday_Departures": g.apply(lambda d: d["weekday"].sum()) / WEEKDAYS,
    "Avg_Weekend_Departures": g.apply(lambda d: (~d["weekday"]).sum()) / WEEKEND_DAYS,
    "Avg_Weekday_Morning_Departures": g.apply(lambda d: (d["weekday"] & d["hour"].between(7, 9)).sum()) / WEEKDAYS,
    "Avg_Weekday_Evening_Departures": g.apply(lambda d: (d["weekday"] & d["hour"].between(16, 18)).sum()) / WEEKDAYS,
}).reset_index()
features.to_csv(OUT / "Station_Features_with_names.csv", index=False)
features.drop(columns=["Start station number", "Start station"]).to_csv(
    OUT / "Weka_Station_Features_Sample.csv", index=False)
print(f"Stations: {len(features)}")
