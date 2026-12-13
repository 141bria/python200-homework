The pipeline didn't run cleanly on the first attempt because it couldn't find my Supabase URL
, so I copied my .env file from Week 10 into Week 11. The Prefect UI showed that all 4 tasks were completed with 0 failed or crashed runs, and one of the tasks had to retry. I think the LLM summaries were accurate and useful because they explained why it would or wouldn't be an ideal day to run based on the weather conditions.
May 11, 2023 stood out to me becasue the summary expalined why warm temps, recent rain, and moderate winds made it less ideal for running.
One thing i would change is to fetch weather data hourly instead of daily since it could be raining one hour and stop in a few hours.
