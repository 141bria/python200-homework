#Prefect Orchestration#
#Q1#
# The difference between a task and a flow in Prefect is that a task is a single unit of work, while a flow manages a set of tasks. I would not decorate the temperature conversion function with a task because ot's a smiple calculatio that doesnt require monitoring retries.#
#Q2#
from prefect import task
@task(retries=3,retry_delay_seconds = 30)
def call_api():
    pass
#Q3#
#I would click on the failed transform task and look at the logs to see what went wrong. I would expect to find printed info, error messages, and the traceback showing where did the error occur.#

#Production Patterns#
#Q1#
#raise_for_status() stops the task when an HTTP error occurs and tells you what went wrong. This prevents incorect info from continuing through the pipeline. If the API returns a 500 error, the downstream task wont run. Using print("error") only prints the error but allows the pipeline to continue potentially passing incorrect info that could be harder to fix later.#
#Q2#
#Upsert protects you from duplicating records that were already uploaded before the pipeline crashed. It updates exsisting records and inserts any new records. If we had used insert instead,we would get an error because those dates already exsist in the database.#
#Q3#
from prefect.logging import get_run_logger
@task
def load_enriched(enrichment_records:list)-> None:
    logger = get_run_logger()
    logger.info(f"Upserted {len(enrichment_records)} enrichment records.")

#Q4#
# The incremental processing check helps with idempotency by skipping records that have already been processed and saved. If we removed it, it could cost more money and take more time becasue we're constantly processing the same 365 records. It could also cause incosistent data becasue the LLM could generate different recommendations each time.#