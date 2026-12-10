                            #ML vs. LLM in Pipelines#
#Q1#
#The ML classifier makes predicitions while the LLM adds the natual language to explain the prediction. ML is good for making predictions based on the data it was trained on, while the LLM is good at understanding and generating language. If we swapped them, the ML classifier wouldn't be able to make a recommendation and the LLM could make inaccurate predicitions.#

#Q2#
# For converitng a date string to day of the week, I'd use determinstic code; I'd use this because it's a simple task/instruction to follow.#
#For classifying a job posting, I'd use LLM because it requires reading and comprehending what each is#
#For predicting a customer churn, I'd use ML because it's good at making predictions based on learned patterns.#
#For normalizing inconsistent city names I'd use a LLM since it requires an understanding of different varations of a city name that ultimatley refers to the same location.#
#For summing a column of revenue figures, I'd use Deterministic code because taking the sum of something is arithmetic.#
#Q3#
# Incremental processing ensures the pipeline only does new work on each run. It's important because we may beed to add 10 new dates versus reprocessing all 365 days. The cost would be more because we're running everything all over again. As far as data correctness, the records that already exist could be overwritten with different recommendations.#

                            #Prompt Design#
#Q1#
SYSTEM_PROMPT = (
    "You are writing a two-sentence running recommendation for a daily weather summary app."
    "The first sentence will state the predicition"
    "The second sentence explains the reasoning behind the predicition."
    "You will receive weather conditions for a single day and a machine learning prediction about whether the day is good for running."
    "Write exactly two sentences - direct practocal, and specific to the conditions."
    "Do not use bullet points,headers, or phrases like 'Based on the data'."
)
#We would need to change the validation logic to return None if the number of sentences isn't equal to two. Otherwise , it would need to return the text.#
#Q2#
import time
import os
from dotenv import load_dotenv
from openai import OpenAI
def call_with_retry(client, messages, max_retries=3):
    for i in range (max_retries):
        try:
            response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
            )
            return response
        except Exception as e:
            print(e)
            if i < max_retries -1:
                time.sleep(2)
                print("2 seconds later")
    return None
#I would use this in a production pipeline if the API fails so it can try again instead of stopping the entire pipeline.#