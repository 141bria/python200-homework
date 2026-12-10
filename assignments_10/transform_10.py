#Video link:https://youtu.be/uKsKwNO1EMA#

## Step 1: Incremental Read##
import os 
from dotenv import load_dotenv
from supabase import create_client
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"),os.getenv("SUPABASE_KEY"))
fetch_weather_raw = supabase.table("weather_raw").select("*").execute()

fetch_weather_enriched = supabase.table("weather_enriched").select("date").execute()
already_done = {row["date"]for row in fetch_weather_enriched.data}
to_classify = [row for row in fetch_weather_raw.data if row["date"]not in already_done]
print(f"Records to classify: {len(to_classify)}(skipping{len(already_done)})already enriched")
print(len(fetch_weather_raw.data))

#Step 2: ML Transform #
import os 
from dotenv import load_dotenv
from openai import OpenAI
from weather_model import WeatherClassifier
classifier = WeatherClassifier("models/weather_classifier.pkl")
predictions = classifier.predict(to_classify)

good = sum(1 for p in predictions if p.label == "good")
confidences =[p.probability for p in predictions]
print(f"Good days predicted: {good}/{len(predictions)}")
if confidences:
    print(f"Confidence range:{min(confidences):.2f}-{max(confidences):.2f}")
enriched_records = []
for row,prediction in zip(to_classify,predictions):
    enriched_records.append({
        "date": row["date"],
        "good_for_running":prediction.label == "good",
        "confidence": round(prediction.probability,4),
    })
print("Sample enrichment records:")
for r in enriched_records[:3]:
    print(r)
#Step 3: LLM Transform#
SYSTEM_PROMPT = (
    "You are writing a one sentence running recommendation for a daily weather summary app."
    "You will receive weather conditions for a single day and a machine learning prediction "
    "about whether the day is good for running. "
    "Write exactly one sentence — direct, practical, and specific to the conditions. "
    "Do not use bullet points, headers, or phrases like 'Based on the data'."
)
def make_user_message(row,good_for_running, confidence):
    prediction_text = "good_for_running" if good_for_running else "not ideal for running"
    return(
         f"Date: {row['date']}\n"
        f"High: {row['temperature_2m_max']}°C, Low: {row['temperature_2m_min']}°C\n"
        f"Precipitation: {row['precipitation_sum']} mm\n"
        f"Max wind speed: {row['wind_speed_10m_max']} km/h\n"
        f"Model prediction: {prediction_text} (confidence: {confidence:.0%})"
)
load_dotenv()
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
for i, record in enumerate(enriched_records):
    raw_row = next(r for r in to_classify if r["date"] == record["date"]) 
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": make_user_message(
                        raw_row,
                        record["good_for_running"],
                        record["confidence"],
                    ),
                },
            ],
            max_tokens=100,
        )

        summary = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"  API error on {record['date']}: {e}")
        summary = "Recommendation unavailable."


    record["llm_summary"] = summary

    if (i + 1) % 50 == 0:
        print(f"  Enriched {i + 1} / {len(enriched_records)} records...")
# Step 4: Load #
response = (
    supabase.table("weather_enriched")
    .upsert(enriched_records, on_conflict="date")
    .execute()
)
print(f"Upserted {len(response.data)} rows into weather_enriched")

#Step 5: Verify#
check = supabase.table("weather_enriched").select("*").limit(5).execute()
for row in check.data:
    print(f"{row['date']} | good={row['good_for_running']} | conf={row['confidence']:.2f}")
    print(f"  {row['llm_summary']}")
    print()

# Count how many were classified as good
good_count = (
    supabase.table("weather_enriched")
    .select("date", count="exact")
    .eq("good_for_running", True)
    .execute()
)
print(f"Good-for-running days in weather_enriched: {good_count.count}")
#Comments#
# I believe most of the LLM summaries correctly reflect the weather features and the model's predictions. One that stood out was Jan 10, it had a confidence score of 1 & explained why the conditions were good for running. Jan 9 seemed off because there was no precipatation, but the recommendation didn't clearly explain why running wasn't recommended. This could be becasue the LLM relied more on the model's prediction than explaining the weather conditions.#

# Step 7: Orchestrate with Prefect #
from prefect import task, flow
@task
def read_new_records():
    raw_rows = supabase.table("weather_raw").select("*").execute().data
    already_done = {r["date"] for r in supabase.table("weather_enriched").select("date").execute().data}
    return [r for r in raw_rows if r["date"] not in already_done]
@task
def classify(records):
    predictions = classifier.predict(records)
    return [
        {
            "date":             row["date"],
            "good_for_running": pred.label == "good",
            "confidence":       round(pred.probability, 4),
            "llm_summary":      None,
        }
        for row, pred in zip(records, predictions)
    ]
@task
def enrich(enrichment_records, raw_records):
    by_date = {r["date"]: r for r in raw_records}
    for record in enrichment_records:
        raw = by_date[record["date"]]
        prediction_text = "good for running" if record["good_for_running"] else "not ideal for running"
        user_message = (
            f"Date: {raw['date']}\n"
            f"High: {raw['temperature_2m_max']}°C, Low: {raw['temperature_2m_min']}°C\n"
            f"Precipitation: {raw['precipitation_sum']} mm\n"
            f"Max wind speed: {raw['wind_speed_10m_max']} km/h\n"
            f"Model prediction: {prediction_text} (confidence: {record['confidence']:.0%})"
        )
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                max_tokens=100,
            )
            record["llm_summary"] = response.choices[0].message.content.strip() or "Recommendation unavailable."
        except Exception as e:
            print(f"API error on {record['date']}: {e}")
            record["llm_summary"] = "Recommendation unavailable."
    return enrichment_records
@task
def load(enrichment_records):
    result = supabase.table("weather_enriched").upsert(enrichment_records, on_conflict="date").execute()
    return len(result.data)
@flow(log_prints=True)
def double_transform_flow():
    records = read_new_records()
    if not records:
        print("Nothing to do — all records already enriched.")
        return

    print(f"Processing {len(records)} new records")
    enrichment_records = classify(records)
    enrichment_records = enrich(enrichment_records, records)
    count = load(enrichment_records)
    print(f"Loaded {count} enriched records")


if __name__ == "__main__":
    double_transform_flow()
    #Comments on Step 7#
# If I chose a different city than the one I originally used, I wouldn't expect the predictions to be as accurate.
# This is because the model was trained on a specific city's weather data.
# The LLM is purely additive and doesn't have the ability to override the ML classifier.
# This could cause the LLM to rely too much on the prediction instead of explaining the actual weather conditions.
# My main concerns with processing 50,000 records instead of 365 would be cost and processing time.
# I would address this by using incremental processing to avoid processing records that have already been enriched.