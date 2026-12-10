import getpass
import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen


DASHBOARD = "Olist | Vendas e entregas"


def formats(**columns):
    """Formato brasileiro (1.234,56) por coluna; moeda=True acrescenta R$."""
    settings = {}
    for column, (decimals, currency) in columns.items():
        style = {"number_separators": ",.", "decimals": decimals}
        if currency:
            style.update(number_style="currency", currency="BRL", currency_style="symbol")
        settings[json.dumps(["name", column], ensure_ascii=False, separators=(",", ":"))] = style
    return {"column_settings": settings}


QUESTIONS = (
    ("Faturamento mensal (R$)", "line",
     'select month_start as "Mês", revenue as "Faturamento (R$)" '
     "from gold.sales_monthly order by month_start",
     formats(**{"Faturamento (R$)": (0, True)})),
    ("Ticket médio (R$)", "line",
     'select month_start as "Mês", average_ticket as "Ticket médio (R$)" '
     "from gold.sales_monthly order by month_start",
     formats(**{"Ticket médio (R$)": (2, True)})),
    ("Pedidos por mês", "bar",
     'select month_start as "Mês", orders_placed as "Pedidos" '
     "from gold.sales_monthly order by month_start",
     formats(Pedidos=(0, False))),
    ("Categorias mais vendidas (unidades)", "row",
     'select category_name as "Categoria", units_sold as "Unidades vendidas" '
     "from gold.category_sales order by units_sold desc, category_name limit 7",
     formats(**{"Unidades vendidas": (0, False)})),
    ("Faturamento por região (R$)", "bar",
     'select region as "Região", sum(revenue) as "Faturamento (R$)" from gold.sales_by_region '
     'group by region order by 2 desc',
     {**formats(**{"Faturamento (R$)": (0, True)}), "graph.y_axis.labels_enabled": False}),
    ("Entregas em atraso (%)", "line",
     'select month_start as "Mês", late_rate_pct as "Entregas em atraso (%)" '
     "from gold.sales_monthly order by month_start",
     formats(**{"Entregas em atraso (%)": (1, False)})),
    ("Nota média dos clientes", "line",
     'select month_start as "Mês", average_review as "Nota média" '
     "from gold.sales_monthly order by month_start",
     {**formats(**{"Nota média": (2, False)}),
      "graph.y_axis.auto_range": False, "graph.y_axis.min": 1, "graph.y_axis.max": 5}),
)


class Metabase:
    def __init__(self, url):
        self.url = url.rstrip("/")
        self.session = None

    def request(self, method, route, payload=None):
        headers = {"Content-Type": "application/json"}
        if self.session:
            headers["X-Metabase-Session"] = self.session
        body = json.dumps(payload).encode() if payload is not None else None
        request = Request(self.url + "/api" + route, data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=45) as response:
                return json.load(response)
        except HTTPError as error:
            detail = error.read().decode(errors="replace")
            raise RuntimeError(f"Metabase {method} {route}: HTTP {error.code} {detail}") from error

    def login(self, email, password):
        self.session = self.request("POST", "/session", {"username": email, "password": password})["id"]


def provision(api, database_name):
    databases = api.request("GET", "/database")["data"]
    database = next((item for item in databases if item["name"] == database_name), None)
    if database is None:
        raise ValueError(f"Conexão {database_name!r} não encontrada no Metabase.")

    dashboards = api.request("GET", "/dashboard")
    dashboard = next((item for item in dashboards if item["name"] == DASHBOARD), None)
    if dashboard is None:
        dashboard = api.request("POST", "/dashboard", {"name": DASHBOARD})

    dashboard_id = dashboard["id"]
    route = f"/dashboard/{dashboard_id}"
    dashboard = api.request("GET", route)
    existing = {tile["card_id"]: tile for tile in dashboard["dashcards"] if tile.get("card_id")}
    cards = {card["name"]: card for card in api.request("GET", "/card")
             if card.get("name") and card.get("collection_id") == dashboard.get("collection_id")}

    tiles = []
    for index, (name, display, query, settings) in enumerate(QUESTIONS):
        payload = {
            "name": name,
            "display": display,
            "collection_id": dashboard.get("collection_id"),
            "dataset_query": {
                "lib/type": "mbql/query",
                "database": database["id"],
                "stages": [{"lib/type": "mbql.stage/native", "native": query}],
            },
            "visualization_settings": settings,
        }
        if name in cards:
            card = api.request("PUT", f"/card/{cards[name]['id']}", payload)
        else:
            card = api.request("POST", "/card", payload)
        card_id = card["id"]
        tiles.append({
            "id": existing.get(card_id, {}).get("id", -index - 1),
            "card_id": card_id,
            "row": (index // 2) * 5,
            "col": (index % 2) * 12,
            "size_x": 12,
            "size_y": 5,
            "parameter_mappings": [],
        })
    api.request("PUT", route, {"dashcards": tiles})
    return dashboard_id


def main():
    url = os.getenv("METABASE_URL", "http://localhost:3000").rstrip("/")
    database = os.getenv("METABASE_DATABASE", "Olist")
    api = Metabase(url)
    email = os.getenv("METABASE_EMAIL") or input("E-mail do Metabase: ")
    password = os.getenv("METABASE_ADMIN_PASSWORD") or getpass.getpass("Senha do Metabase: ")
    api.login(email, password)
    dashboard_id = provision(api, database)
    print(f"{url}/dashboard/{dashboard_id}")


if __name__ == "__main__":
    main()
