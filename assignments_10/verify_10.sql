-- Step 1 --
SELECT weather_raw.date
FROM weather_raw
LEFT JOIN weather_enriched
ON weather_raw.date = weather_enriched.date
WHERE weather_enriched.date IS NULL 
ORDER BY weather_raw.date

-- Step 1 Commment: total rows 367, first date 2023-01-01, last date 2026-11-27 -- 