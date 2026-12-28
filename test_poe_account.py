import base64
import hashlib
from threading import Thread
from unittest import TestCase, mock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

import poe_account as poe


class AccountTests(TestCase):
    @mock.patch.object(poe, "poe_client", return_value="")
    @mock.patch.object(poe, "browser")
    def test_unregistered(self, browser, client):
        result = poe.handle(
            "poe-login", {"url": "https://api.poe.com/v1", "protocol": "chat"}
        )
        self.assertIn("not registered", result["status"])
        browser.assert_not_called()

    @mock.patch.object(poe, "router_exchange", return_value="dummy")
    def test_router_loopback(self, exchange):
        params = {}

        def launch(url):
            params.update(parse_qs(urlsplit(url).query))

            def callback():
                with urlopen(params["callback_url"][0] + "?code=router", timeout=3):
                    pass

            Thread(target=callback).start()

        config = {"url": "https://openrouter.ai/api/v1", "protocol": "chat"}
        with mock.patch.object(poe, "browser", launch):
            self.assertEqual(poe.handle("openrouter-login", config)["key"], "dummy")
        code, verifier = exchange.call_args.args
        self.assertEqual(code, "router")
        digest = hashlib.sha256(verifier.encode()).digest()
        self.assertEqual(
            params["code_challenge"][0],
            base64.urlsafe_b64encode(digest).decode().rstrip("="),
        )

    @mock.patch.object(poe, "api", return_value={"api_key": "dummy"})
    def test_loopback_and_pkce(self, api):
        params = {}
        responses = []

        def callback():
            for state in ("wrong", params["state"]):
                try:
                    with urlopen(
                        params["redirect_uri"] + "?code=test&state=" + state, timeout=3
                    ) as response:
                        responses.append(response.status)
                except HTTPError as exc:
                    responses.append(exc.code)

        thread = Thread(target=callback)

        def launch(url):
            params.update({k: v[0] for k, v in parse_qs(urlsplit(url).query).items()})
            thread.start()

        with mock.patch.object(poe, "browser", launch):
            self.assertEqual(poe.login("client")["key"], "dummy")
        thread.join()
        self.assertEqual(responses, [400, 200])
        form = api.call_args.kwargs["form"]
        digest = hashlib.sha256(form["code_verifier"].encode()).digest()
        self.assertEqual(
            params["code_challenge"],
            base64.urlsafe_b64encode(digest).decode().rstrip("="),
        )
        self.assertEqual(form["redirect_uri"], params["redirect_uri"])

    @mock.patch.object(poe, "api")
    def test_usage(self, api):
        api.side_effect = [
            {"current_point_balance": 1234},
            {"data": [{"cost_points": 10}, {"cost_points": 3}]},
        ]
        status = poe.usage("dummy")["status"]
        self.assertIn("1,234 points available", status)
        self.assertIn("13 points used", status)

    @mock.patch.object(poe, "api")
    def test_other_provider(self, api):
        poe.handle("poe-usage", {"url": "https://example.com", "key": "dummy"})
        api.assert_not_called()
