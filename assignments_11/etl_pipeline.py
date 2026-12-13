#Video :https://youtu.be/iecnPMYtpv8#
#Setting Up#
import os
import json
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
from weather_model import WeatherClassifier
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"),os.getenv('SUPABASE_KEY'))
openai_client= OpenAI(api_key=os.environ["OPENAI_API_KEY"])

with open("models/weather_classifier_metadata.json") as f:
    metadata = json.load(f)
FEATURES = metadata["features"]

SYSTEM_PROMPT = ("You are writing a one sentence recommendation for a daily weather summary app."
"You will receive weather condtions for one day and a machine learning prediction explaining if the day is good for running."
"Write exactly one sentence be direct, pratical, and specific to the conditions."
"Do not use headers, bullet points, or phrases like 'Based on the data'.")

# Extract Task #
import requests
from prefect import task

LATITUDE = 36.1627
LONGITUDE = -86.7816
@task(retries=2, retry_delay_seconds=10)
def extract() -> list :
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": "2023-01-01",
        "end_date": "2023-12-31",
        "daily": FEATURES, 
        "timezone":"America/Chicago"
    }
    response = requests.get(url,params=params)
    response.raise_for_status()
    daily = response.json()["daily"]
    records = [
        {
            "date": daily["time"][c],
            "temperature_2m_max": daily["temperature_2m_max"][c],
             "temperature_2m_min": daily["temperature_2m_min"][c],
            "precipitation_sum": daily["precipitation_sum"][c],
            "wind_speed_10m_max": daily["wind_speed_10m_max"][c]
        }
        for c in range(len(daily["time"]))
    ]
    print(f"Extracted {len(records)} daily records.")
    return records

# Loading Raw Task#
@task(retries=2,retry_delay_seconds=5)
def load_raw(records) -> None:
    response = (
        supabase.table("weather_raw")
        .upsert(records,on_conflict="date")
        .execute()
    )
    print(f"Upserted {len(response.data)} rows into weather_raw")

#Transform Task#
@task
def transform(raw_records:list) -> list:
    response = (
        supabase.table("weather_enriched")
        .select("date")
        .execute()
    )
    to_enrich = []
    enriched_data = [d["date"] for d in response.data] 
    for r in raw_records:
        if r["date"] not in enriched_data:
            to_enrich.append(r)

    classifier = WeatherClassifier("models/weather_classifier.pkl")
    predictions = classifier.predict(to_enrich)
    enrichment_records = []
    for i, p in enumerate(predictions):
        label = p.label 
        probability = p.probability
        weather_record = to_enrich[i]
        user_message = (
            f'Date:{weather_record["date"]}\n'
            f'High:{weather_record["temperature_2m_max"]}°C, Low:{weather_record["temperature_2m_min"]}°C\n'
            f'Precipitation:{weather_record["precipitation_sum"]}mm\n'
            f'Max Wind Speed:{weather_record["wind_speed_10m_max"]}km/h\n'
            f'Model prediction:{label} confidence:{probability:.0%}'
        )
        enriched_record = {
            "date": weather_record["date"], 
            "good_for_running": label == "good", 
            "confidence": probability,
            "llm_summary": None
        }
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role":"system","content":SYSTEM_PROMPT},
                    {"role":"user","content":user_message},
                ]
            )
            enriched_record["llm_summary"] = response.choices[0].message.content.strip() or "Recommendation not available"
        except Exception as e:
            print(f"LLM error for {weather_record['date']}: {e}")
            enriched_record["llm_summary"] = "Recommendation not available"
        enrichment_records.append(enriched_record)
        if (i+1) % 50 == 0:
            print(f"LLM enriched {i+1}/{len(to_enrich)} records")

    print(f"Transform complete: {len(enrichment_records)} records enriched")
    return enrichment_records

#Load enriched task#
@task(retries=2, retry_delay_seconds=5)
def load_enriched(enrichment_records):
    if not enrichment_records:
        print(f"There's nothing to load")
        return
    response = (
        supabase.table("weather_enriched")
        .upsert(enrichment_records,on_conflict="date")
        .execute()
    )
    print(f"Upserted{len(response.data)} records into weather_enriched")
#Flow Task#
from prefect import flow
@flow(log_prints=True)
def etl_pipeline():
    raw_records = extract()
    load_raw(raw_records)
    enrichment_records = transform(raw_records)
    load_enriched(enrichment_records)
    print("Pipeline complete.")
if __name__ == "__main__":
    etl_pipeline()