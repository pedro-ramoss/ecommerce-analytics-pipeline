FROM apache/airflow:2.10.5-python3.11
COPY requirements.txt /tmp/pipeline-requirements.txt
RUN pip install --no-cache-dir "apache-airflow==2.10.5" "psycopg[binary]==3.2.9" \
    && python -m venv /home/airflow/dbt-env \
    && /home/airflow/dbt-env/bin/pip install --no-cache-dir -r /tmp/pipeline-requirements.txt \
    && ln -s /home/airflow/dbt-env/bin/dbt /home/airflow/.local/bin/dbt
