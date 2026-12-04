"""Build the Pages download site from the current GitHub release."""
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


def main():
    repo = os.environ["GH_REPO"]
    root = Path(__file__).resolve().parents[1]
    release = json.loads(subprocess.check_output(
        ["gh", "api", f"repos/{repo}/releases/latest"], text=True,
    ))
    tag = release["tag_name"]
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError(f"Expected a stable vX.Y.Z release tag, got {tag!r}")
    version = tag[1:]
    prefix = f"https://github.com/{repo}/releases"
    assets = {asset["name"]: asset["browser_download_url"] for asset in release["assets"]}

    def asset_url(name):
        url = assets.get(name)
        if url != f"{prefix}/download/{tag}/{name}":
            raise ValueError(f"Missing release asset: {name}")
        return url

    values = {
        "VERSION": version,
        "APK_URL": asset_url(f"mtg-table-{version}.apk"),
        "CHECKSUM_URL": asset_url("SHA256SUMS.txt"),
        "RELEASE_URL": f"{prefix}/tag/{tag}",
    }
    out = root / "_site"
    out.mkdir(exist_ok=True)
    source = (root / "website/index.html").read_text()
    (out / "index.html").write_text(re.sub(
        r"\{\{([A-Z_]+)\}\}", lambda match: html.escape(values[match[1]], quote=True), source,
    ))
    shutil.copyfile(root / "website/style.css", out / "style.css")


if __name__ == "__main__":
    main()
