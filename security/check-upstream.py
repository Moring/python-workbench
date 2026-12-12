"""Report release drift; never silently replace reviewed checksums."""
import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
entries = {repo: item["tag"] for repo, item in json.loads((root / "development/tools.lock.json").read_text()).items()}
entries["sigstore/cosign"] = json.loads((root / "deployment/cosign.lock.json").read_text())["version"]
entries.update({item["repo"]: item["tag"] for item in json.loads((root / "security/scanners.lock.json").read_text()).values()})
for repo, pinned in entries.items():
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest", headers={"User-Agent": "python-workbench"})
    with urllib.request.urlopen(request, timeout=30) as response:
        latest = json.load(response)["tag_name"]
    if pinned != latest:
        print(f"::warning::{repo}: locked {pinned}, upstream {latest}; review advisories and update checksum lock")
    else:
        print(f"{repo}: {pinned} current")
