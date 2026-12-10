-- Step 1 --
SELECT weather_raw.date
FROM weather_raw
LEFT JOIN weather_enriched
ON weather_raw.date = weather_enriched.date
WHERE weather_enriched.date IS NULL 
ORDER BY weather_raw.date

-- Step 1 Commment: total rows 367, first date 2023-01-01, last date 2026-11-27 -- 
-- After transform: 0 rows were returned -- 

-- Step 6: Verify with SQL -- 
SELECT good_for_running, COUNT (*)
FROM weather_enriched
GROUP BY good_for_running

-- Step 6 comment: Good for running -- 
-- True: 130 -- 
-- False : 237 --

--Query 1 went from 367 records to 0 because all the records were enriched. This shows that incremental processing keeps us from processing the same recordds again. Yes, Query 2 matched my Python results in Step 5. Both showed 130 days were good for running.