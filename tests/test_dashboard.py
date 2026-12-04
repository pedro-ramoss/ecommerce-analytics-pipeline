from pipeline.dashboard import DASHBOARD, QUESTIONS, provision


class FakeMetabase:
    def __init__(self):
        self.dashboard = None
        self.cards = []
        self.tiles = []

    def request(self, method, route, payload=None):
        if route == "/database":
            return {"data": [{"id": 3, "name": "Olist"}]}
        if route == "/dashboard":
            if method == "POST":
                self.dashboard = {"id": 10, **payload}
                return self.dashboard
            return [self.dashboard] if self.dashboard else []
        if route == "/dashboard/10":
            if method == "PUT":
                self.tiles = [
                    {**tile, "id": abs(tile["id"])}
                    for tile in payload["dashcards"]
                ]
            return {**self.dashboard, "dashcards": self.tiles}
        if route == "/card":
            if method == "POST":
                card = {"id": 100 + len(self.cards), **payload}
                self.cards.append(card)
                return card
            return self.cards
        return next(card for card in self.cards if route == f"/card/{card['id']}")


def test_provision_creates_and_reuses_dashboard_and_questions():
    api = FakeMetabase()
    assert provision(api, "Olist") == 10
    assert api.dashboard["name"] == DASHBOARD
    assert len(api.cards) == len(api.tiles) == len(QUESTIONS)
    first_tiles = list(api.tiles)
    assert provision(api, "Olist") == 10
    assert api.tiles == first_tiles
    assert len(api.cards) == len(QUESTIONS)
