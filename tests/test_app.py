import unittest
from unittest.mock import patch, Mock
import requests
from app import app, validate_query, read_page


class ApiTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def fake(self, body=None, status=200):
        response=Mock()
        response.status_code=status
        response.ok=200 <= status < 300
        response.json.return_value=body if body is not None else {
            "info":{"count":1,"pages":1,"next":None,"prev":None},
            "results":[{"id":1,"name":"Rick Sanchez","status":"Alive"}],
        }
        return response

    def test_index(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_health(self):
        response=self.client.get("/health")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json["proveedor_externo"],"no_verificado")

    @patch("app.requests.get")
    def test_character_success(self, mock_get):
        mock_get.return_value=self.fake()
        res=self.client.get("/api/explore?resource=character&name=Rick&status=alive&species=Human&page=1")
        self.assertEqual(res.status_code,200)
        self.assertTrue(res.json["ok"])
        self.assertEqual(res.json["results"][0]["name"],"Rick Sanchez")
        self.assertEqual(mock_get.call_args.kwargs["params"]["species"],"Human")
        self.assertEqual(mock_get.call_args.kwargs["timeout"],8)

    @patch("app.requests.get")
    def test_episode_resource(self, mock_get):
        mock_get.return_value=self.fake()
        self.assertTrue(self.client.get("/api/explore?resource=episode&name=Pilot").json["ok"])
        self.assertTrue(mock_get.call_args.args[0].endswith("/episode"))

    @patch("app.requests.get")
    def test_location_resource(self, mock_get):
        mock_get.return_value=self.fake()
        self.assertTrue(self.client.get("/api/explore?resource=location").json["ok"])
        self.assertTrue(mock_get.call_args.args[0].endswith("/location"))

    def test_bad_resource(self):
        self.assertEqual(self.client.get("/api/explore?resource=admin").status_code,400)

    def test_bad_page(self):
        self.assertEqual(self.client.get("/api/explore?page=xyz").status_code,400)

    def test_negative_page(self):
        self.assertEqual(self.client.get("/api/explore?page=-1").status_code,400)

    def test_oversized_name(self):
        self.assertEqual(self.client.get("/api/explore?name="+"x"*81).status_code,400)

    def test_bad_status(self):
        self.assertEqual(self.client.get("/api/explore?status=invalid").status_code,400)

    @patch("app.requests.get")
    def test_remote_not_found(self, mock_get):
        mock_get.return_value=self.fake(status=404)
        self.assertEqual(self.client.get("/api/explore?name=nope").status_code,404)

    @patch("app.requests.get")
    def test_remote_timeout(self,mock_get):
        mock_get.side_effect=requests.Timeout()
        self.assertEqual(self.client.get("/api/explore").status_code,504)

    @patch("app.requests.get")
    def test_remote_connection_error(self,mock_get):
        mock_get.side_effect=requests.ConnectionError()
        self.assertEqual(self.client.get("/api/explore").status_code,502)

    @patch("app.requests.get")
    def test_remote_server_error(self,mock_get):
        mock_get.return_value=self.fake(status=500)
        self.assertEqual(self.client.get("/api/explore").status_code,502)

    @patch("app.requests.get")
    def test_invalid_json(self,mock_get):
        resp=self.fake()
        resp.json.side_effect=ValueError("bad")
        mock_get.return_value=resp
        self.assertEqual(self.client.get("/api/explore").status_code,502)

    @patch("app.requests.get")
    def test_incomplete_payload(self,mock_get):
        mock_get.return_value=self.fake(body={"invalid":True})
        self.assertEqual(self.client.get("/api/explore").status_code,502)

    @patch("app.requests.get")
    def test_detail(self,mock_get):
        mock_get.return_value=self.fake(body={"id":4,"name":"Summer"})
        response=self.client.get("/api/detail/character/4")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json["item"]["id"],4)

    def test_invalid_detail(self):
        self.assertEqual(self.client.get("/api/detail/invalid/4").status_code,400)

    def test_read_page(self):
        self.assertEqual(read_page("https://rickandmortyapi.com/api/character?page=2"),2)
        self.assertIsNone(read_page(None))

    @patch("app.requests.get")
    def test_pagination(self,mock_get):
        mock_get.return_value=self.fake(body={"info":{"count":50,"pages":3,"next":"https://rickandmortyapi.com/api/location?page=3","prev":"https://rickandmortyapi.com/api/location?page=1"},"results":[]})
        response=self.client.get("/api/explore?resource=location&page=2")
        self.assertEqual(response.json["pagination"]["next"],3)
        self.assertEqual(response.json["pagination"]["prev"],1)

if __name__ == "__main__": unittest.main()
