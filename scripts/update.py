"""Generate the manifest only for a complete stable Clash Lite release."""
import json
import re
import sys
from pathlib import Path

release = json.load(sys.stdin.buffer)
tag = release["tag_name"]
if release["draft"] or release["prerelease"] or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
    raise SystemExit("Expected a stable vX.Y.Z release")
version = tag[1:]
base = f"https://github.com/ClashLite/Clash-Lite/releases/download/{tag}"
assets = {a["name"]: a for a in release["assets"]}


def package(arch):
    name = f"ClashLite-{version}-windows-{arch}.zip"
    asset = assets[name]
    url = f"{base}/{name}"
    digest = asset.get("digest") or ""
    if (asset["state"] != "uploaded" or asset["browser_download_url"] != url
            or not re.fullmatch("sha256:[a-f0-9]{64}", digest)):
        raise SystemExit(f"Invalid asset: {name}")
    return url, digest[7:]


def entry(arch):
    url, checksum = package(arch)
    return {"url": url, "hash": checksum}


manifest = {
    "version": version,
    "description": "Lightweight desktop proxy client powered by Concord",
    "homepage": "https://github.com/ClashLite/Clash-Lite",
    "license": {
        "identifier": "PolyForm-Noncommercial-1.0.0",
        "url": f"https://github.com/ClashLite/Clash-Lite/blob/{tag}/LICENSE",
    },
    "architecture": {"64bit": entry("x64"), "arm64": entry("arm64")},
    "bin": "clashlite.exe",
    "shortcuts": [["clashlite.exe", "Clash Lite"]],
}
Path("bucket/clashlite.json").write_bytes((json.dumps(manifest, indent=4) + "\n").encode())
