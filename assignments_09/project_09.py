#Week 9 video below#
# https://youtu.be/_pYTgk_1XtE #
#Step 1: Extract#
import requests
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude":  36.53,
    "longitude": -87.36,
    "start_date": "2023-01-01",
    "end_date":   "2023-12-31",
    "daily": [
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_sum",
        "wind_speed_10m_max",
    ],
    "timezone": "America/Chicago",
}
response = requests.get(url,params=params)
response.raise_for_status()
data = response.json()
print(len(data["daily"]["time"]))
#Step 2: Transform#
daily = data["daily"]
records = [
    {
     "date":               daily["time"][i],
        "temperature_2m_max": daily["temperature_2m_max"][i],
        "temperature_2m_min": daily["temperature_2m_min"][i],
        "precipitation_sum":  daily["precipitation_sum"][i],
        "wind_speed_10m_max": daily["wind_speed_10m_max"][i],
    }
    for i in range(len(daily["time"]))   
]
print(f"Prepared{len(records)}records")
print("First record:", records[0])
print("Last record:", records[-1])
#For a full year, I expected 364 records. I got a total of 365 records, the difference was by 1, & I was thinking about indexing starting at 0 vs counting the total number of records. 365 is correct#
#Step 3: Load#
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
supabse = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
response = (
    supabse.table("weather_raw")
    .upsert(records,on_conflict="date")
    .execute()
)
print(f"Upserted{len(response.data)} rows into weather_raw")
#This tells me that idempotency allows us to run the same pipeline multiple times without creating duplicate records. The row count stays the same because it simply updates the records that already exsist.#

#Step 4: Verify#
total_count = supabse.table("weather_raw").select("date",count="exact").execute()
print(f"Rows in weather_raw:{total_count.count}")
dates = [row["date"] for row in total_count.data]
print("Earliest date:", min(dates))
print("Latest date:", max(dates))
response = (
    supabse.table("weather_raw")
    .select("*")
    .eq("date","2023-07-04")
    .execute()
)
print(response.data)