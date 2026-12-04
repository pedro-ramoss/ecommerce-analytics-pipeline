import csv
import hashlib
import io
import logging
import os
from pathlib import Path


TABLES = {
    "orders": ("order_id", "customer_id", "order_status", "order_purchase_timestamp",
               "order_delivered_customer_date", "order_estimated_delivery_date"),
    "customers": ("customer_id", "customer_unique_id", "customer_city", "customer_state"),
    "order_items": ("order_id", "order_item_id", "product_id", "seller_id", "price", "freight_value"),
    "products": ("product_id", "product_category_name"),
    "sellers": ("seller_id", "seller_city", "seller_state"),
    "order_payments": ("order_id", "payment_sequential", "payment_type", "payment_value"),
    "order_reviews": ("review_id", "order_id", "review_score", "review_creation_date",
                      "review_answer_timestamp"),
}

LOGGER = logging.getLogger(__name__)


def input_paths(directory):
    paths = {table: Path(directory) / f"olist_{table}_dataset.csv" for table in TABLES}
    missing = [str(path) for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("CSVs ausentes: " + ", ".join(missing))
    return paths


def csv_rows(stream, required, name):
    reader = csv.reader(stream, strict=True)
    header = next(reader, [])
    if len(set(header)) != len(header) or not set(required).issubset(header):
        raise ValueError(f"{name}: cabeçalho inválido")
    positions = [header.index(column) for column in required]
    count = 0
    for row in reader:
        if len(row) != len(header):
            raise ValueError(f"{name}: linha {reader.line_num} com número incorreto de campos")
        count += 1
        yield tuple(row[position] or None for position in positions)
    if not count:
        raise ValueError(f"{name}: arquivo sem dados")


def load_file(cursor, table, path):
    from psycopg import sql

    columns = TABLES[table]
    relation = sql.Identifier("bronze", table)
    with path.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
        cursor.execute("SELECT sha256 FROM bronze.loads WHERE table_name = %s", (table,))
        if cursor.fetchone() == (digest,):
            LOGGER.info("%s: arquivo já carregado", table)
            return
        raw.seek(0)
        definitions = sql.SQL(", ").join(sql.SQL("{} text").format(sql.Identifier(col)) for col in columns)
        cursor.execute(sql.SQL("CREATE TABLE IF NOT EXISTS {} ({})").format(relation, definitions))
        cursor.execute(sql.SQL("TRUNCATE {}").format(relation))
        copy_query = sql.SQL("COPY {} ({}) FROM STDIN").format(
            relation, sql.SQL(", ").join(map(sql.Identifier, columns))
        )
        count = 0
        with io.TextIOWrapper(raw, encoding="utf-8-sig", newline="") as stream:
            with cursor.copy(copy_query) as copy:
                for row in csv_rows(stream, columns, path.name):
                    copy.write_row(row)
                    count += 1
            raw.seek(0)
            if hashlib.file_digest(raw, "sha256").hexdigest() != digest:
                raise RuntimeError(f"{path.name}: arquivo alterado durante a carga")
        cursor.execute(
            """
            INSERT INTO bronze.loads (table_name, sha256, row_count)
            VALUES (%s, %s, %s)
            ON CONFLICT (table_name) DO UPDATE
            SET sha256 = excluded.sha256, row_count = excluded.row_count, loaded_at = CURRENT_TIMESTAMP
            """,
            (table, digest, count),
        )
        LOGGER.info("%s: %s linhas enviadas ao PostgreSQL", table, count)


def ingest():
    import psycopg

    paths = input_paths(os.getenv("OLIST_DATA_DIR", "data"))
    try:
        with psycopg.connect(
            host=os.getenv("WAREHOUSE_HOST", "localhost"),
            port=os.getenv("WAREHOUSE_PORT", "5432"),
            dbname=os.getenv("WAREHOUSE_DB", "olist"),
            user=os.getenv("WAREHOUSE_USER", "olist"),
            password=os.getenv("WAREHOUSE_PASSWORD", "olist_local"),
            connect_timeout=10,
        ) as connection, connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(20241204)")
            cursor.execute("CREATE SCHEMA IF NOT EXISTS bronze")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bronze.loads (
                    table_name text PRIMARY KEY,
                    sha256 text NOT NULL,
                    row_count bigint NOT NULL,
                    loaded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            for table, path in paths.items():
                load_file(cursor, table, path)
    except Exception:
        LOGGER.exception("Falha na carga Bronze")
        raise
    LOGGER.info("Carga Bronze concluída")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ingest()
