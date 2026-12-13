--Step 5: Verify with SQL--
--Query 1: Row count and date range -- 
SELECT COUNT(*) as total_rows,
MIN(date),
MAX(date) 
FROM weather_raw;
-- Result: --
--total_rows | earliest_date | latest_date
-- 367       | 2023-01-01    | 2026-11-27


--Query 2: Missing values -- 
SELECT COUNT (*) 
FROM weather_raw
WHERE temperature_2m_max is NULL
    OR temperature_2m_min is NULL
    OR precipitation_sum is NULL
    OR wind_speed_10m_max is NULL;
-- Result: --
-- 0 --

-- Yes, my SQL results did match my Python results from Step 4.
-- Yes, the row count was what expected becasue there were 365 rows for 2023 and 2 additional rows from the warmup, giving me a total of 367. Yes, I expected the latest date to give me this outcome becasue I added data from 2026 during the warmup -- 