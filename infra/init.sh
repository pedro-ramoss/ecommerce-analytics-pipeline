#!/bin/bash
set -eu
psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -v ON_ERROR_STOP=1 -v metabase_password="$METABASE_PASSWORD" <<'SQL'
CREATE DATABASE airflow;
CREATE ROLE metabase LOGIN PASSWORD :'metabase_password';
CREATE DATABASE metabase OWNER metabase;
CREATE SCHEMA gold;
GRANT USAGE ON SCHEMA gold TO metabase;
ALTER DEFAULT PRIVILEGES IN SCHEMA gold GRANT SELECT ON TABLES TO metabase;
SQL
