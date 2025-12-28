# =========================================================
# EARTHQUAKE DATA PROJECT – FULL PIPELINE (TASK 1 to TASK 5)
# =========================================================

# ---------- IMPORTS ----------
import requests
import pandas as pd
import matplotlib.pyplot as plt
import mysql.connector

# =========================================================
# TASK 1: DATA COLLECTION
# =========================================================
print("🚀 TASK 1: DATA COLLECTION STARTED")

all_data = []
years = [2020, 2021, 2022, 2023, 2024]

for year in years:
    for month in range(1, 13):
        start_date = f"{year}-{month:02d}-01"
        end_date = f"{year+1}-01-01" if month == 12 else f"{year}-{month+1:02d}-01"

        print(f"Fetching data for {start_date}")

        params = {
            "format": "geojson",
            "starttime": start_date,
            "endtime": end_date
        }

        try:
            response = requests.get(
                "https://earthquake.usgs.gov/fdsnws/event/1/query",
                params=params
            )

            if response.status_code == 200:
                data = response.json()
                for feature in data["features"]:
                    props = feature["properties"]
                    geom = feature["geometry"]

                    all_data.append({
                        "time": props.get("time"),
                        "updated": props.get("updated"),
                        "latitude": geom["coordinates"][1],
                        "longitude": geom["coordinates"][0],
                        "depth_km": geom["coordinates"][2],
                        "mag": props.get("mag"),
                        "place": props.get("place")
                    })

        except Exception as e:
            print("Error:", e)

df_raw = pd.DataFrame(all_data)
df_raw["time"] = pd.to_datetime(df_raw["time"], unit="ms", errors="coerce")
df_raw["updated"] = pd.to_datetime(df_raw["updated"], unit="ms", errors="coerce")

df_raw.to_csv("earthquake_raw_data.csv", index=False)
print("✅ Task 1 completed: earthquake_raw_data.csv saved")


# =========================================================
# TASK 2: DATA CLEANING
# =========================================================
print("\n🧹 TASK 2: DATA CLEANING STARTED")

df = df_raw[['time', 'latitude', 'longitude', 'depth_km', 'mag', 'place']]
df = df.dropna()

df['date'] = df['time'].dt.date
df['event_time'] = df['time'].dt.time
df = df.drop(columns=['time'])

df.columns = [
    'latitude',
    'longitude',
    'depth_km',
    'magnitude',
    'place',
    'date',
    'time'
]

df.to_csv("earthquake_cleaned_data.csv", index=False)
print("✅ Task 2 completed: earthquake_cleaned_data.csv saved")


# =========================================================
# TASK 3: EXPLORATORY DATA ANALYSIS (EDA)
# =========================================================
print("\n📊 TASK 3: EDA STARTED")

print(f"Total earthquakes: {len(df)}")

max_mag = df['magnitude'].max()
print("\nStrongest Earthquake(s):")
print(df[df['magnitude'] == max_mag][['date', 'place', 'magnitude', 'depth_km']])

df['date'] = pd.to_datetime(df['date'])
df['year'] = df['date'].dt.year

print("\nYear-wise Earthquake Count:")
print(df['year'].value_counts().sort_index())

print("\nTop 10 Earthquake-Prone Locations:")
print(df['place'].value_counts().head(10))

print("✅ Task 3 completed")


# =========================================================
# TASK 4: VISUALIZATION
# =========================================================
print("\n📈 TASK 4: VISUALIZATION STARTED")

# Year-wise count
plt.figure()
df['year'].value_counts().sort_index().plot(kind='bar')
plt.xlabel("Year")
plt.ylabel("Earthquake Count")
plt.title("Year-wise Earthquake Count")
plt.tight_layout()
plt.savefig("yearwise_earthquakes.png")
plt.close()

# Magnitude distribution
plt.figure()
plt.hist(df['magnitude'], bins=20)
plt.xlabel("Magnitude")
plt.ylabel("Frequency")
plt.title("Magnitude Distribution")
plt.tight_layout()
plt.savefig("magnitude_distribution.png")
plt.close()

# Depth vs Magnitude
plt.figure()
plt.scatter(df['depth_km'], df['magnitude'], alpha=0.5)
plt.xlabel("Depth (km)")
plt.ylabel("Magnitude")
plt.title("Depth vs Magnitude")
plt.tight_layout()
plt.savefig("depth_vs_magnitude.png")
plt.close()

print("✅ Task 4 completed: PNG files saved")


# =========================================================
# TASK 5: STORE DATA IN MYSQL
# =========================================================
print("\n🗄️ TASK 5: MYSQL STORAGE STARTED")

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root123",
        database="earthquake_db"
    )

    cursor = conn.cursor()

    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO earthquakes
            (latitude, longitude, depth_km, magnitude, place, date, time)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            row['latitude'],
            row['longitude'],
            row['depth_km'],
            row['magnitude'],
            row['place'],
            row['date'],
            row['time']
        ))

    conn.commit()
    conn.close()
    print("✅ Task 5 completed: Data inserted into MySQL")

except Exception as e:
    print("❌ MySQL Error:", e)


print("\n🎉 ALL TASKS COMPLETED SUCCESSFULLY")
