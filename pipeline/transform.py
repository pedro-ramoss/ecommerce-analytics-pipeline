import os
import subprocess


def build():
    project = os.getenv("DBT_PROJECT_DIR", "dbt")
    env = dict(os.environ, DBT_LOG_PATH="/tmp/olist-dbt-logs", DBT_TARGET_PATH="/tmp/olist-dbt-target")
    subprocess.run(
        ["dbt", "build", "--project-dir", project, "--profiles-dir", project],
        env=env,
        check=True,
    )


if __name__ == "__main__":
    build()
