
import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("rainfall_data.csv")

rainfall = "Telemetry Hourly Rainfall (mm)"
date_col = "Data Acquisition Time"

df["Data Acquisition Time"] = pd.to_datetime(
    df["Data Acquisition Time"],
    dayfirst=True,
    errors="coerce"
)

print("\n========== 1. DATASET OVERVIEW ==========")
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Stations:", df["Station"].nunique())
print("Districts:", df["District"].nunique())
print("\nColumn names:")
print(df.columns.tolist())

print("\n========== 2. MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== 3. DUPLICATE RECORDS ==========")
print("Duplicate rows:", df.duplicated().sum())

print("\n========== 4. RAINFALL STATISTICS ==========")
print(df[rainfall].describe())

print("\n========== 5. RAINFALL DATA QUALITY ==========")
print("Negative values:", (df[rainfall] < 0).sum())
print("Zero values:", (df[rainfall] == 0).sum())
print("Positive values:", (df[rainfall] > 0).sum())
print("Above 100 mm:", (df[rainfall] > 100).sum())
print("Above 200 mm:", (df[rainfall] > 200).sum())
print("Exactly 511.5 mm:", (df[rainfall] == 511.5).sum())

print("\n========== 6. RAINFALL DISTRIBUTION ==========")
print("Below 0:", (df[rainfall] < 0).sum())
print("0 to 10:", ((df[rainfall] >= 0) & (df[rainfall] <= 10)).sum())
print("10 to 50:", ((df[rainfall] > 10) & (df[rainfall] <= 50)).sum())
print("50 to 100:", ((df[rainfall] > 50) & (df[rainfall] <= 100)).sum())
print("Above 100:", (df[rainfall] > 100).sum())

print("\n========== 7. EXTREME RAINFALL RECORDS ==========")
print(
    df.nlargest(15, rainfall)[
        ["Station", "District", date_col, rainfall]
    ].to_string(index=False)
)

print("\n========== 8. NEGATIVE RAINFALL RECORDS ==========")
print(
    df[df[rainfall] < 0][
        ["Station", "District", date_col, rainfall]
    ].to_string(index=False)
)

print("\n========== 9. GUPTKASHI STATION ==========")
g = df[df["Station"] == "Guptkashi_1"]
print("Total records:", len(g))
print("511.5 mm readings:", (g[rainfall] == 511.5).sum())
print("\nMost common readings:")
print(g[rainfall].value_counts().head(15))

print("\n========== 10. STATION-WISE ANALYSIS ==========")
print(
    df.groupby("Station")[rainfall]
    .agg(["count", "mean", "max", "min"])
    .sort_values("mean", ascending=False)
    .head(15)
)

print("\n========== 11. DISTRICT-WISE ANALYSIS ==========")
print(
    df.groupby("District")[rainfall]
    .agg(["count", "mean", "max", "min"])
    .sort_values("mean", ascending=False)
)

print("\n========== 12. DATE RANGE ==========")
print("Start date:", df[date_col].min())
print("End date:", df[date_col].max())

# Create a separate analysis dataset.
# Negative values are marked as missing, not replaced with zero.
clean_df = df.copy()
clean_df.loc[clean_df[rainfall] < 0, rainfall] = pd.NA

# Save for further investigation and analysis.
clean_df.to_csv("rainfall_analysis.csv", index=False)

print("\nAnalysis dataset saved as rainfall_analysis.csv")

# Graph 1: Rainfall distribution
plt.figure(figsize=(10, 5))
clean_df[rainfall].dropna().hist(bins=40)
plt.title("Rainfall Distribution")
plt.xlabel("Rainfall (mm)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("rainfall_distribution.png")
plt.show()

# Graph 2: District-wise average rainfall
district_avg = clean_df.groupby("District")[rainfall].mean().sort_values()

plt.figure(figsize=(10, 6))
district_avg.plot(kind="barh")
plt.title("Average Rainfall by District")
plt.xlabel("Average Rainfall (mm)")
plt.tight_layout()
plt.savefig("district_rainfall.png")
plt.show()

print("\n========== EDA COMPLETED ==========")
