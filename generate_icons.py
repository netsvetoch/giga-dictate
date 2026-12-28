"""Embed original models.dev logos in the settings app."""

import ast
import json
from pathlib import Path
import sys
import tarfile
from generate_providers import presets


def build(catalog, archive, src):
    rows = presets(json.loads(Path(catalog).read_text()), with_ids=True)
    providers = ast.literal_eval((src / "providers.in").read_text()[1:])
    if providers[1:] != [row[:3] for row in rows]:
        raise ValueError("Catalog does not match providers.in")
    dest = src / "logos"
    dest.mkdir(exist_ok=True)
    entries = ["&["]
    with tarfile.open(archive) as tar:
        root = tar.getnames()[0].split("/")[0]
        for i, (*_, key) in enumerate(rows, 1):
            svg = tar.extractfile(f"{root}/providers/{key}/logo.svg").read()
            (dest / f"{i}.svg").write_bytes(svg)
            entries.append(f'    include_bytes!("logos/{i}.svg"),')
    (src / "logos.in").write_text("\n".join(entries) + "\n]\n")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
