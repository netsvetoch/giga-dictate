import json
import time
import urllib.request
from urllib.parse import urlencode

import translation


def fetch(config):
    translation.validate_server(config)
    api = config.get("protocol", "chat")
    base = config["url"].rstrip("/")
    params = {}
    if api == "cohere":
        base = base.removesuffix("/v2") + "/v1" if base.endswith("/v2") else base
        params["endpoint"] = "chat"
    elif api == "gemini":
        params["pageSize"] = 100
    elif api == "anthropic":
        params["limit"] = 100
    opener = urllib.request.build_opener(translation.NoRedirect)
    deadline = time.monotonic() + 20
    names = set()
    seen = set()
    for _ in range(30):
        url = base + "/models" + ("?" + urlencode(params) if params else "")
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError
        req = urllib.request.Request(url, headers=translation.api_headers(config))
        with opener.open(req, timeout=min(remaining, 12)) as response:
            data = json.loads(response.read(12_000_000))
        items = data.get("models" if api in ("gemini", "cohere") else "data", [])
        for item in items:
            if not isinstance(item, dict):
                continue
            name = item.get("name" if api in ("gemini", "cohere") else "id")
            if not isinstance(name, str) or not name.isprintable() or len(name) > 512:
                continue
            if api == "gemini":
                if "generateContent" not in item.get(
                    "supportedGenerationMethods", ["generateContent"]
                ):
                    continue
                name = name.removeprefix("models/")
            if name.strip():
                names.add(name.strip())
        if api == "gemini":
            param, cursor = "pageToken", data.get("nextPageToken")
        elif api == "cohere":
            param, cursor = "page_token", data.get("next_page_token")
        else:
            param, cursor = (
                "after_id",
                data.get("last_id") if data.get("has_more") else None,
            )
        if not cursor:
            break
        if cursor in seen:
            raise ValueError("Repeated page")
        seen.add(cursor)
        params[param] = cursor
    else:
        raise ValueError("Too many pages")
    return sorted(names, key=str.casefold)
