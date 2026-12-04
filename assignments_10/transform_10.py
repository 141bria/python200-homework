## Step 1: Incremental Read##
import os 
from dotenv import load_dotenv
from supabase import create_client
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"),os.getenv("SUPABASE_KEY"))
fetch_weather_raw = supabase.table("weather_raw").select("*").execute()

fetch_weather_enriched = supabase.table("weather_enriched").select("date").execute()