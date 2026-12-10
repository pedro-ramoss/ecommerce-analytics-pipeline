import csv
import os
from decimal import Decimal

import pytest

from pipeline.ingest import TABLES, ingest
from pipeline.transform import build


pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION") != "1", reason="Requer um PostgreSQL de teste"
)

ROWS = {
    "orders": [
        ("o1", "c1", "delivered", "2018-01-02 12:00", "2018-01-09 21:00", "2018-01-08"),
        ("o2", "c2", "canceled", "2018-01-03 12:00", "", "2018-01-08"),
        ("o3", "c1", "delivered", "2018-01-04 12:00", "2018-01-08 23:00", "2018-01-08"),
        # Fora do período de análise: não pode aparecer nos indicadores.
        ("o4", "c1", "delivered", "2016-10-05 12:00", "2016-10-20 12:00", "2016-10-10"),
    ],
    "customers": [("c1", "u1", "sao paulo", "SP"), ("c2", "u2", "recife", "PE")],
    "order_items": [
        ("o1", 1, "p1", "s1", 80, 10),
        ("o1", 2, "p1", "s1", 20, 5),
        ("o2", 1, "p2", "s1", 999, 5),
        ("o3", 1, "p2", "s1", 40, 5),
        ("o4", 1, "p1", "s1", 500, 5),
    ],
    "products": [("p1", "livros"), ("p2", "")],
    "sellers": [("s1", "curitiba", "PR")],
    "order_payments": [("o1", 1, "credit_card", 90), ("o1", 2, "voucher", 25), ("o3", 1, "boleto", 45),
                       ("o4", 1, "boleto", 505)],
    "order_reviews": [
        ("r1", "o1", 2, "2018-01-09", "2018-01-10"),
        ("r2", "o1", 5, "2018-01-10", "2018-01-11"),
        ("r3", "o3", 3, "2018-01-10", "2018-01-11"),
        ("r4", "o4", 1, "2016-10-21", "2016-10-22"),
    ],
}


def write_csv(folder, table, rows):
    with (folder / f"olist_{table}_dataset.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(TABLES[table])
        writer.writerows(rows)


def test_warehouse_reloads_changed_snapshot_and_preserves_state_on_failure(tmp_path, monkeypatch):
    import psycopg

    monkeypatch.setenv("OLIST_DATA_DIR", str(tmp_path))
    for table, rows in ROWS.items():
        write_csv(tmp_path, table, rows)

    ingest()
    build()

    def query(statement):
        with psycopg.connect(
            host=os.environ["WAREHOUSE_HOST"],
            port=os.environ["WAREHOUSE_PORT"],
            dbname=os.environ["WAREHOUSE_DB"],
            user=os.environ["WAREHOUSE_USER"],
            password=os.environ["WAREHOUSE_PASSWORD"],
        ) as connection:
            return connection.execute(statement).fetchall()

    loads = query("select * from bronze.loads order by table_name")
    ingest()
    assert query("select * from bronze.loads order by table_name") == loads
    assert query(
        "select orders_placed, revenue, average_ticket, late_rate_pct, average_review from gold.sales_monthly"
    ) == [(3, Decimal("140"), Decimal("70"), Decimal("50"), Decimal("4"))]
    assert query(
        "select item_count, paid_total, review_score, delay_days from gold.fct_orders where order_id = 'o1'"
    ) == [(2, Decimal("115"), 5, 1)]
    assert query("select delay_days from gold.fct_orders where order_id = 'o4'") == [(10,)]
    assert query("select region, revenue from gold.sales_by_region") == [("Sudeste", Decimal("140"))]
    assert query("select category_name, units_sold, revenue from gold.category_sales order by 1") == [
        ("Livros", 2, Decimal("100")), ("Sem categoria", 1, Decimal("40"))
    ]

    write_csv(tmp_path, "order_items", [ROWS["order_items"][0], *ROWS["order_items"][2:]])
    write_csv(tmp_path, "order_reviews", [])
    with pytest.raises(ValueError, match="sem dados"):
        ingest()
    assert query("select * from bronze.loads order by table_name") == loads
    assert query("select count(*) from bronze.order_items") == [(5,)]

    write_csv(tmp_path, "order_reviews", ROWS["order_reviews"])
    ingest()
    revised = query("select * from bronze.loads order by table_name")
    assert [row[0] for row, old in zip(revised, loads, strict=True) if row != old] == ["order_items"]
    build()
    assert query("select revenue from gold.sales_monthly") == [(Decimal("120"),)]
