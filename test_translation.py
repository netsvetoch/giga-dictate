import json
import unittest
from unittest.mock import patch

import translation as tr


class ProtocolTests(unittest.TestCase):
    def test_protocols(self):
        block = {"type": "text", "text": "Hello"}
        cases = {
            "chat": (
                "/chat/completions",
                {"choices": [{"message": {"content": "Hello"}}]},
            ),
            "responses": (
                "/responses",
                {
                    "status": "completed",
                    "output": [
                        {"type": "reasoning"},
                        {
                            "type": "message",
                            "content": [{"type": "output_text", "text": "Hello"}],
                        },
                    ],
                },
            ),
            "anthropic": (
                "/messages",
                {"stop_reason": "end_turn", "content": [{"type": "thinking"}, block]},
            ),
            "gemini": (
                "/models/test:generateContent",
                {
                    "candidates": [
                        {
                            "finishReason": "STOP",
                            "content": {
                                "parts": [
                                    {"thought": True, "text": "skip"},
                                    {"text": "Hello"},
                                ]
                            },
                        }
                    ]
                },
            ),
            "cohere": (
                "/chat",
                {"finish_reason": "COMPLETE", "message": {"content": [block]}},
            ),
        }
        for api, (suffix, response) in cases.items():
            with (
                self.subTest(api=api),
                patch.object(tr.urllib.request, "build_opener") as opener,
            ):
                opener.return_value.open.return_value.__enter__.return_value.read.return_value = json.dumps(
                    response
                ).encode()
                c = dict(
                    tr.defaults,
                    protocol=api,
                    url="https://example.org/v1/",
                    model="test",
                    key="dummy",
                )
                self.assertEqual(tr.translate("Привет", c), "Hello")
                req = opener.return_value.open.call_args.args[0]
                self.assertEqual(req.full_url, "https://example.org/v1" + suffix)
                headers = {k.lower(): v for k, v in req.header_items()}
                key = {"anthropic": "x-api-key", "gemini": "x-goog-api-key"}.get(
                    api, "authorization"
                )
                self.assertEqual(
                    headers[key], "Bearer dummy" if key == "authorization" else "dummy"
                )
                self.assertIn("Привет", str(json.loads(req.data)))

    def test_incomplete(self):
        for api, data in [
            ("chat", {"choices": [{"finish_reason": "length"}]}),
            ("responses", {"status": "incomplete"}),
            ("anthropic", {"stop_reason": "max_tokens"}),
            ("gemini", {"candidates": [{"finishReason": "SAFETY"}]}),
            ("cohere", {"finish_reason": "MAX_TOKENS"}),
        ]:
            with self.assertRaises(ValueError):
                tr.parse(data, api)

    def test_legacy_and_model_path(self):
        c = dict(tr.defaults, url="https://example.org/v1", model="model")
        del c["protocol"]
        self.assertTrue(tr.request("test", c).full_url.endswith("/chat/completions"))
        with self.assertRaises(ValueError):
            tr.request("test", dict(c, protocol="gemini", model="../other"))
