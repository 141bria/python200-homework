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
    record["llm_summary"] = summary

    if (i + 1) % 50 == 0:
        print(f"  Enriched {i + 1} / {len(enriched_records)} records...")