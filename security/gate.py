"""Reject critical/high findings, missing or empty scanner results. Unknown severity is reported."""
import collections
import json
import sys
from pathlib import Path

directory = Path(sys.argv[1])
trivy = json.loads((directory / "trivy.json").read_text())
grype = json.loads((directory / "grype.json").read_text())
sbom = json.loads((directory / "sbom.syft.json").read_text())
if not trivy.get("Results") or not sbom.get("artifacts") or not isinstance(grype.get("matches"), list):
    sys.exit("Incomplete scan or empty package inventory")
if trivy.get("Metadata", {}).get("OS", {}).get("Family") not in ("debian",):
    sys.exit("Expected a recognized Debian OS; investigate scanner coverage")
counts = {}
for name, findings in (
    ("trivy", [v.get("Severity", "UNKNOWN") for r in trivy["Results"] for v in (r.get("Vulnerabilities") or [])]),
    ("grype", [m.get("vulnerability", {}).get("severity", "UNKNOWN") for m in grype["matches"]]),
):
    counts[name] = dict(collections.Counter(v.upper() for v in findings))
print(json.dumps(counts, indent=2))
(directory / "summary.json").write_text(json.dumps(counts, indent=2) + "\n")
if any(c.get("HIGH", 0) or c.get("CRITICAL", 0) for c in counts.values()):
    sys.exit("Release blocked by HIGH or CRITICAL vulnerabilities")
