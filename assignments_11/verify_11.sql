-- SQL Summary Report -- 
-- Query 1 --
SELECT COUNT(*),MAX(loaded_at)
FROM weather_raw;
--Result-- 
    -- 367 --
-- Query 2 --
SELECT COUNT(*),
MAX(enriched_at),
ROUND((SELECT COUNT(*) FROM weather_enriched WHERE good_for_running = true)*100.0/COUNT(*),1) AS percentage
FROM weather_enriched;
--Result-- 
    -- count is 367 & 35.4% --

-- Reflections -- 
-- 1. No because I used the same dates from the previous weeks. DEFAULT now() created the timestamps when the records were first inserted. My transform task skipped 365 dates becasue they had already been enriched. -- 
-- 2. Yes, I expected the percentage of good days for running to be around my percentage because it frequenlty rains in TN & gets cold in certain months. --