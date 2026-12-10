#Setting Up#
import os
import json
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"),os.getenv('SUPABASE_KEY'))
openai_client= OpenAI(api_key=os.environ["OPENAI_API_KEY"])

with open("models/weather_classifier_metadata.json") as f:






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