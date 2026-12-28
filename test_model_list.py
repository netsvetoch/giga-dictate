import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import model_list
import translation


class ModelLists(unittest.TestCase):
    def test_pages(self):
        for api in ("chat", "responses", "anthropic", "gemini", "cohere"):
            with self.subTest(api=api), patch("urllib.request.build_opener") as factory:
                config = dict(
                    translation.defaults,
                    protocol=api,
                    url="https://example.org/v2/",
                    key="test",
                )
                if api == "gemini":
                    items = {
                        "models": [
                            {"name": "models/z"},
                            {
                                "name": "embed",
                                "supportedGenerationMethods": ["embedContent"],
                            },
                        ]
                    }
                    cursor, param = {"nextPageToken": "a+b"}, "pageToken"
                elif api == "cohere":
                    items = {"models": [{"name": "z"}]}
                    cursor, param = {"next_page_token": "a+b"}, "page_token"
                else:
                    items = {"data": [{"id": "z"}]}
                    cursor, param = {"has_more": True, "last_id": "a+b"}, "after_id"
                send = factory.return_value.open
                send.return_value.__enter__.return_value.read.side_effect = [
                    json.dumps(items | cursor),
                    json.dumps(items),
                ]
                self.assertEqual(model_list.fetch(config), ["z"])
                req = send.call_args.args[0]
                url = urlsplit(req.full_url)
                self.assertEqual(
                    url.path, "/v1/models" if api == "cohere" else "/v2/models"
                )
                self.assertEqual(parse_qs(url.query)[param], ["a+b"])
                self.assertNotIn("test", req.full_url)
                if api == "cohere":
                    self.assertEqual(parse_qs(url.query)["endpoint"], ["chat"])

    def test_no_insecure_server(self):
        with self.assertRaises(ValueError):
            model_list.fetch(dict(translation.defaults, url="http://example.org"))
