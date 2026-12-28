"""Stable GitHub releases for the packaged COSMIC application."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.request import urlopen

REPO = "netsvetoch/giga-dictate"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
SCRIPT = "/usr/lib/giga-dictate/updates.py"


def version(value):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        raise ValueError("Unsupported version")
    return tuple(map(int, value.split(".")))


def candidate(current, release):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not tag.startswith("v"):
        raise ValueError("Expected a stable release")
    latest = tag[1:]
    if version(latest) <= version(current):
        return None
    name = f"giga-dictate_{latest}_amd64.deb"
    for asset in release["assets"]:
        if asset["name"] == name and asset["state"] == "uploaded":
            digest = asset["digest"]
            if re.fullmatch(r"sha256:[a-f0-9]{64}", digest or ""):
                return latest, name, digest[7:]
    raise ValueError("Verified package unavailable")


def check():
    current = subprocess.check_output(
        ["/usr/bin/dpkg-query", "-W", "-f=${Version}", "giga-dictate"], text=True
    ).strip()
    with urlopen(API, timeout=15) as response:
        return current, candidate(current, json.load(response))


def install(package, requested):
    # Recheck metadata after authorization. Never install a user-writable file.
    if not package or package[0] != requested:
        raise ValueError("Release changed")
    latest, name, digest = package
    url = f"https://github.com/{REPO}/releases/download/v{latest}/{name}"
    with tempfile.TemporaryDirectory(dir="/var/tmp") as folder:
        path = Path(folder) / name
        sha = hashlib.sha256()
        with urlopen(url, timeout=60) as response, path.open("xb") as out:
            while chunk := response.read(1024 * 1024):
                sha.update(chunk)
                out.write(chunk)
        if sha.hexdigest() != digest:
            raise ValueError("Checksum mismatch")
        subprocess.run(
            ["/usr/bin/apt-get", "-y", "--no-remove", "install", str(path)], check=True
        )


def main(action):
    if action == "install":
        subprocess.run([
            "/usr/bin/pkexec", "/usr/bin/python3", "-I", SCRIPT, "apply", sys.argv[2]
        ], check=True, stdout=sys.stderr)
        return {"status": "Installed. Sign out and back in to reload Giga Dictate."}
    current, package = check()
    if action == "apply":
        install(package, sys.argv[2])
    elif action == "notify" and package:
        subprocess.run(["notify-send", "Giga Dictate update available",
                        f"Install {package[0]} in GigaAM 4 → Preferences."])
    elif action == "check":
        if package:
            return {"status": f"Version {current} → {package[0]}", "available": package[0]}
        return {"status": f"Version {current} is up to date."}


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1])))
