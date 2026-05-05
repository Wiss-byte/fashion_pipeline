from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {"owner": "fashion_team", "retries": 1, "retry_delay": timedelta(minutes=5)}

with DAG(
    dag_id="fashion_pipeline",
    default_args=default_args,
    description="Pipeline Fashion Trends",
    schedule="@hourly",
    start_date=datetime(2026, 4, 26),
    catchup=False,
    tags=["fashion"]
) as dag:

    scrape_and_transform = BashOperator(
        task_id="scrape_and_transform",
        bash_command="cd /mnt/c/fashion_pipeline/transformations && python3 transform.py",
    )

    send_to_kafka = BashOperator(
        task_id="send_to_kafka",
        bash_command="cd /mnt/c/fashion_pipeline && python3 producer.py",
    )

    scrape_and_transform >> send_to_kafka
