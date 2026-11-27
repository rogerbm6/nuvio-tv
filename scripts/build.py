#!/usr/bin/env python3
"""Build the browser edition of Nuvio TV for Philips Titan OS (and other TV browsers).

Downloads the official NuvioTVSmart Tizen package from the upstream releases,
unpacks it (a .wgt is a plain ZIP of the web app) and applies the patches:

  1. main.js     -> run in "browser" platform mode instead of "tizen"
                    (Tizen mode plays through Samsung AVPlay, absent in browsers)
  2. index.html  -> drop Tizen-only scripts, load patches/titan-remote.js first
  3. add tools/keytest.html (remote-control diagnostics page)

Usage:
  python3 scripts/build.py [--tag 1.4.9] [--out site]
"""

import argparse
import io
import json
import os
import re
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

UPSTREAM = "NuvioMedia/NuvioTVSmart"
ROOT = Path(__file__).resolve().parent.parent
ASSET_PATTERN = re.compile(r"^NuvioTV-Tizen-.*\.wgt$")


def github_json(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "nuvio-tv-builder"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as resp:
        return json.load(resp)


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nuvio-tv-builder"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return resp.read()


def find_release(tag):
    base = f"https://api.github.com/repos/{UPSTREAM}/releases"
    release = github_json(f"{base}/tags/{tag}" if tag else f"{base}/latest")
    for asset in release.get("assets", []):
        if ASSET_PATTERN.match(asset["name"]):
            return release["tag_name"], asset["browser_download_url"]
    sys.exit(f"No Tizen .wgt asset found in release {release.get('tag_name')}")


def replace_once(text, old, new, label):
    if old not in text:
        sys.exit(f"Patch failed ({label}): expected text not found. Upstream layout changed?")
    return text.replace(old, new, 1)


def patch_main_js(path):
    text = path.read_text(encoding="utf-8")
    text = replace_once(
        text,
        'window.__NUVIO_PLATFORM__ = "tizen";',
        'window.__NUVIO_PLATFORM__ = "browser";',
        "main.js platform",
    )
    # Tizen-only companion services (torrent EngineFS, plugin network service).
    text = re.sub(
        r"(window\.__NUVIO_TIZEN_[A-Z_]+_SERVICE_ENABLED__\s*=\s*)true;", r"\1false;", text
    )
    path.write_text(text, encoding="utf-8")


def patch_index_html(path, version):
    text = path.read_text(encoding="utf-8")
    # Samsung-only scripts: a 404 and a module import that browsers reject.
    text = re.sub(r'\s*<script src="\$WEBAPIS/webapis/webapis\.js"></script>', "", text)
    text = re.sub(
        r'\s*<script type="module">\s*import \* as service from "wrt:service";.*?</script>',
        "",
        text,
        flags=re.S,
    )
    # Load the remote-control shim before anything else.
    text, count = re.subn(
        r"(<title>.*?</title>)",
        rf'\1\n  <script src="titan-remote.js?v={version}"></script>',
        text,
        count=1,
        flags=re.S,
    )
    if count != 1:
        sys.exit("Patch failed (index.html): <title> not found")
    text = replace_once(text, 'src="main.js"', f'src="main.js?v={version}"', "index.html main.js")
    path.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tag", help="upstream release tag (default: latest)")
    parser.add_argument("--out", default=str(ROOT / "site"), help="output directory")
    args = parser.parse_args()

    tag, url = find_release(args.tag)
    print(f"Upstream release {tag}: {url}")
    data = download(url)

    out = Path(args.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    with zipfile.ZipFile(io.BytesIO(data)) as wgt:
        for member in wgt.infolist():
            target = (out / member.filename).resolve()
            if not str(target).startswith(str(out)):
                sys.exit(f"Refusing unsafe path in package: {member.filename}")
        wgt.extractall(out)

    patch_main_js(out / "main.js")
    patch_index_html(out / "index.html", tag)
    (out / "config.xml").unlink(missing_ok=True)  # Tizen widget manifest, unused

    shutil.copy(ROOT / "patches" / "titan-remote.js", out / "titan-remote.js")
    shutil.copy(ROOT / "tools" / "keytest.html", out / "keytest.html")
    (out / ".nojekyll").write_text("")
    (out / "version.json").write_text(json.dumps({"upstream": tag}) + "\n")
    print(f"Built Nuvio TV {tag} (browser edition) in {out}")


if __name__ == "__main__":
    main()
