"""Guard public derivatives. Original proceedings references stay in the source."""
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(
    r"(?<!\d)\d{5}[ .-]?\d{2}[ .-]?\d[ .-]?(?:19|20)\d{2}[ .-]?\d{7}(?!\d)"
    r"|\bI\.?U\.?P\.?[\s:.-]+[A-Z]{0,3}\d{7,}\b|\b(?:LI|LR|LP|TF)\d{9,}\b",
    re.I,
)
FILES = (
    "control-21-22-24-continuity-v1.json", "dp1901-direct-action-state-20260920.json",
    "fiscalia-response-correspondence.json", "matter-identity-registry-v1.people.json",
    "matter-identity-registry-v1.proceedings.json", "ministerio-fiscal-adverse-party-full-notice-v1.json",
    "proceedings-master-public-v1.json", "proceedings-interlinkability-v1.json",
    "valencia-hearing-status-v1.json",
)


def public_value(field, value):
    if field.lower() in {"nig", "iup"}:
        return ""
    marker = "[reservado]" if field.endswith("_es") else "[withheld]" if field.endswith("_en") else "[withheld / reservado]"
    return NUMBER.sub(lambda m: ("IUP " if m[0].upper().startswith("I") else "") + marker, value)


def source_rows():
    with (ROOT / "archive/PROCEEDINGS_MASTER_REGISTER.csv").open(encoding="utf-8-sig", newline="") as f:
        return {r['Master_ID']: r for r in csv.DictReader(f)}


def verify_source(master_id, digest):
    value = source_rows()[master_id]["NIG"]
    if not NUMBER.fullmatch(value) or hashlib.sha256(value.encode()).hexdigest() != digest:
        raise AssertionError("Canonical reference drift for " + master_id)
    return value


def check(obj, name):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in {"nig", "iup"} and v not in ("", None):
                raise AssertionError(f"{name} contains a non-empty tracking field")
            check(k, name)
            check(v, name)
    elif isinstance(obj, list):
        for v in obj:
            check(v, name)
    elif isinstance(obj, (str, int)) and NUMBER.search(str(obj)):
        raise AssertionError(f"{name} contains a court tracking reference")


def audit():
    for name in FILES:
        raw = (ROOT / "assets/data" / name).read_text(encoding="utf-8")
        check(raw, name)
        check(json.loads(raw), name)


if __name__ == "__main__":
    audit()
    print("Public tracking checks passed", len(FILES))
