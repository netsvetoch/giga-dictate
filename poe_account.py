"""Browser sign-in for Poe and OpenRouter, plus Poe usage reporting."""

import base64
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
import subprocess
import time
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, build_opener

from translation import NoRedirect


def browser(url):
    subprocess.Popen(
        ["xdg-open", url],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def api(path, key=None, form=None):
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    body = urlencode(form).encode() if form else None
    req = Request("https://api.poe.com/" + path, body, headers)
    with build_opener(NoRedirect).open(req, timeout=12) as response:
        return json.loads(response.read(2_000_000))


def poe_client(config):
    # Public, application-wide identifier. Keep pre-existing installations working.
    path = Path(__file__).with_name("poe-client-id")
    return (
        os.getenv("POE_CLIENT_ID", "").strip()
        or (path.read_text().strip() if path.is_file() else "")
        or config.get("poe_client", "").strip()
    )


def router_exchange(code, verifier):
    body = json.dumps(
        dict(code=code, code_verifier=verifier, code_challenge_method="S256")
    ).encode()
    request = Request(
        "https://openrouter.ai/api/v1/auth/keys",
        body,
        {"Content-Type": "application/json"},
    )
    with build_opener(NoRedirect).open(request, timeout=12) as response:
        return json.loads(response.read(65536))["key"]


def login(client=None):
    router = client is None
    verifier = secrets.token_urlsafe(32)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).rstrip(b"=")
    state = secrets.token_urlsafe(32)
    callback = "/callback/" + state if router else "/callback"
    result = {}

    class Callback(BaseHTTPRequestHandler):
        timeout = 3

        def log_message(self, *args):
            pass  # Authorization codes must never appear in logs.

        def do_GET(self):
            url = urlsplit(self.path)
            params = parse_qs(url.query)
            if (
                self.headers.get("Host") != host
                or url.path != callback
                or (not router and params.get("state") != [state])
            ):
                self.send_error(400)
                return
            result.update(params or {"error": ["invalid"]})
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"Return to GigaAM settings to check the sign-in result.")

    with HTTPServer(("127.0.0.1", 0), Callback) as server:
        host = f"localhost:{server.server_port}"
        redirect = f"http://{host}{callback}"
        params = dict(code_challenge=challenge, code_challenge_method="S256")
        if router:
            browser(
                "https://openrouter.ai/auth?"
                + urlencode(dict(params, callback_url=redirect))
            )
        else:
            browser(
                "https://poe.com/oauth/authorize?"
                + urlencode(
                    dict(
                        params,
                        client_id=client,
                        redirect_uri=redirect,
                        response_type="code",
                        scope="apikey:create",
                        state=state,
                    )
                )
            )
        deadline = time.monotonic() + 180
        while not result:
            server.timeout = deadline - time.monotonic()
            if server.timeout <= 0:
                return {"status": "Sign-in timed out. Please retry."}
            server.handle_request()
    if "error" in result or len(result.get("code", [])) != 1:
        return {"status": "Sign-in cancelled or rejected."}
    code = result["code"][0]
    if router:
        key = router_exchange(code, verifier)
    else:
        key = api(
            "token",
            form=dict(
                grant_type="authorization_code",
                client_id=client,
                code=code,
                redirect_uri=redirect,
                code_verifier=verifier,
            ),
        )["api_key"]
    if not isinstance(key, str) or not key.strip():
        raise ValueError
    return {"key": key, "status": "Signed in."}


def usage(key):
    points = api("usage/current_balance", key)["current_point_balance"]
    balance = f"{points:,} points available"
    try:
        rows = api("usage/points_history?limit=20", key)["data"]
        spent = sum(row["cost_points"] for row in rows)
        recent = (
            f"{spent:,} points used across the last {len(rows)} account entries"
            if rows
            else "No usage in the last 30 days"
        )
    except (OSError, ValueError, TypeError, KeyError):
        recent = "Usage history unavailable"
    return {"status": f"{balance} · {recent}"}


def handle(cmd, config):
    router = cmd == "openrouter-login"
    endpoint = "https://openrouter.ai/api/v1" if router else "https://api.poe.com/v1"
    if config["url"].rstrip("/") != endpoint or config.get("protocol") != "chat":
        return {"status": "Select the matching provider."}
    try:
        if router:
            return login()
        if cmd == "poe-login":
            client = poe_client(config)
            if not client:
                return {
                    "status": "GigaAM is not registered with Poe yet. API key sign-in is available."
                }
            return login(client)
        if cmd == "poe-usage" and config["key"]:
            return usage(config["key"])
        return {"status": "Sign in or paste an API key."}
    except HTTPError as exc:
        return {"status": f"HTTP {exc.code}. Please sign in again."}
    except Exception:
        return {"status": "Request failed. Check your connection and retry."}
