"""Download explicitly pinned scanner archives, verify SHA256, extract only the executable."""
import hashlib
import json
import platform
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
arch = {"x86_64": "amd64", "aarch64": "arm64"}.get(platform.machine())
if not arch:
    sys.exit("Unsupported architecture")
dest = Path(sys.argv[1]).resolve()
dest.mkdir(parents=True, exist_ok=True)
for tool, entry in json.loads((root / "scanners.lock.json").read_text()).items():
    name, digest = entry[arch]
    url = f"https://github.com/{entry['repo']}/releases/download/{entry['tag']}/{name}"
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp) / name
        with urllib.request.urlopen(url, timeout=120) as response, archive.open("wb") as file:
            shutil.copyfileobj(response, file)
        with archive.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                sys.exit(f"Checksum mismatch: {tool}")
        with tarfile.open(archive) as tar:
            member = next(m for m in tar.getmembers() if Path(m.name).name == tool and m.isfile())
            with tar.extractfile(member) as source, (dest / tool).open("wb") as target:
                shutil.copyfileobj(source, target)
        (dest / tool).chmod(0o755)
