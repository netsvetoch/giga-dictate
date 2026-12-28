"""Notify IndexNow only after GitHub Pages serves the current build."""
import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

base = "https://netsvetoch.github.io/giga-dictate/"
docs = Path(__file__).resolve().parents[2] / "docs"
urls = [node.text for node in ET.parse(docs / "sitemap.xml").findall(".//{*}loc")]
files = {"indexnow.txt": docs / "indexnow.txt", "sitemap.xml": docs / "sitemap.xml"}
for url in urls:
    if not url.startswith(base) or not url.endswith("/") or ".." in url:
        raise ValueError(f"Expected a project directory URL: {url}")
    path = url[len(base):]
    files[path] = docs / path / "index.html"

# Branch deployments run independently of this workflow.
deadline = time.monotonic() + 480
for path, file in files.items():
    expected = file.read_bytes()
    while True:
        try:
            with urlopen(base + path, timeout=15) as response:
                if response.read() == expected:
                    break
        except OSError as error:
            print(error, flush=True)
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Build not live at {base + path}")
        time.sleep(15)

payload = {
    "host": urlsplit(base).hostname,
    "key": files["indexnow.txt"].read_text().strip(),
    "keyLocation": base + "indexnow.txt",
    "urlList": urls,
}
request = Request(
    "https://api.indexnow.org/indexnow",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json; charset=utf-8"},
)
with urlopen(request, timeout=30) as response:
    print(f"IndexNow HTTP {response.status}: {urls}")
    if response.status not in (200, 202):
        raise RuntimeError("Unexpected IndexNow response")
