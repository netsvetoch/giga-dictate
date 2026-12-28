"""Generate the settings preset table from a local models.dev/api.json snapshot."""

import json
import sys
from urllib.parse import urlsplit

overrides = {
    "anthropic": "https://api.anthropic.com/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "google": "https://generativelanguage.googleapis.com/v1beta",
    "cohere": "https://api.cohere.com/v2",
    "groq": "https://api.groq.com/openai/v1",
    "mistral": "https://api.mistral.ai/v1",
    "openai": "https://api.openai.com/v1",
    "xai": "https://api.x.ai/v1",
    "deepinfra": "https://api.deepinfra.com/v1/openai",
    "cerebras": "https://api.cerebras.ai/v1",
    "togetherai": "https://api.together.xyz/v1",
    "perplexity": "https://api.perplexity.ai",
    "venice": "https://api.venice.ai/api/v1",
    "vercel": "https://ai-gateway.vercel.sh/v1",
}


def presets(data, *, with_ids=False):
    names = {}
    for key, item in data.items():
        url = overrides.get(key)
        if not url and item.get("npm") in (
            "@ai-sdk/openai-compatible",
            "@ai-sdk/openai",
            "@openrouter/ai-sdk-provider",
            "@ai-sdk/anthropic",
        ):
            url = item.get("api")
        if not url or any(c in url for c in "${}<>"):
            continue
        u = urlsplit(url)
        if not u.hostname or u.username or u.query or u.fragment:
            continue
        if u.scheme != "https" and not (
            u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1")
        ):
            continue
        name = "Google Gemini" if key == "google" else item["name"]
        api = {
            "google": "gemini",
            "cohere": "cohere",
            "openai": "responses",
            "anthropic": "anthropic",
        }.get(key, "anthropic" if item.get("npm") == "@ai-sdk/anthropic" else "chat")
        names.setdefault((url.rstrip("/"), api), []).append((name, key))
    for key in ("anthropic", "openai", "google"):
        url = overrides[key] + ("/openai" if key == "google" else "")
        names[url, "chat"] = [(data[key]["name"] + " (Chat Completions)", key)]
    rows = []
    for k, v in names.items():
        label = " / ".join(sorted({name for name, key in v}))
        rows.append((label, *k, min(v)[1]) if with_ids else (label, *k))
    return sorted(rows, key=lambda x: x[0].casefold())


if __name__ == "__main__":
    rows = presets(json.load(sys.stdin))
    print('&[\n    ("Custom", "", "chat"),')
    for name, url, api in rows:
        print(
            f'    ({json.dumps(name, ensure_ascii=False)}, {json.dumps(url)}, "{api}"),'
        )
    print("]")
