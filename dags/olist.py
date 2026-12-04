from datetime import timedelta

import pendulum
from airflow.decorators import dag, task

from pipeline.ingest import ingest
from pipeline.transform import build


@dag(
    dag_id="olist_analytics",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=1)},
    tags=["olist"],
)
def olist_analytics():
    @task
    def load_bronze():
        ingest()

    @task
    def build_warehouse():
        build()

    load_bronze() >> build_warehouse()


olist_analytics()
