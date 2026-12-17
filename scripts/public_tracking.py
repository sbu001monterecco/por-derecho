"""Guard public derivatives. Restricted references stay in the historical record."""
import csv
import hashlib
import json
from html import unescape
import unicodedata
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SPACE = r"(?:[ \t\u00a0\u00ad\u2000-\u2015\u202f\u205f\u2060\u2212\ufeff]|&(?:nbsp|shy|ZeroWidthSpace|ndash|mdash|hyphen|#0*160|#x0*a0);)"
SEP = r"(?:[.-]|" + SPACE + r"){0,8}"
NUMBER = re.compile(
    r"(?<!\d)" + SEP.join((r"\d{5}",r"\d{2}",r"\d",r"(?:19|20)\d{2}",r"\d{7}"))
    + r"(?!\d)|\bI\.?U\.?P\.?(?:[\s:.-]|" + SPACE
    + r")+[A-Z]{0,3}\d{7,}\b|\b(?:LI|LR|LP|TF)\d{9,}\b",
    re.I,
)
FILES = (
    "institutional-communications-register-v1.json", "fiscalia-proceedings-link-assertions-v1.json",
    "fiscalia-proceedings-interconnectivity-v1.json",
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


# The superseded register is retained at its original Git object. Bind the
# historical amendment to the one audited privacy projection, including
# shallow CI checkouts, without importing source strings into the website.
HISTORICAL_CSV = "bd2f641d0ee9599dd36c2fdbc57d6093c900f2dd84c9b289b67a036e3b863398"
DISPLAY_CSV = "393ff2acd9d39f55f8ea5366560995adecfdff077e4107c67d8b644b2c1a81db"
REFERENCE_PINS = {
    "TF-CRI-003": "4672c79d85a9e02b6dfa549eedb86cc6f75f9d855748a3f95a3916d549cdfaf1",
    "LZ-CIV-045": "33cc9c13b42f62907edac084db3cf363f1c15c7f561800bf4295f0572606ccb9",
    "GC-CIV-003": "d2ea96ca7af1ba19982baa5907b57c0c9de2d3f4fad3df9d74173daebe8150e6",
    "LZ-JUD-003": "cbcc6148a91798cfb1a94582dbbba2e4b47c06eed2bc8f5756e32c50f1551886",
    "LZ-APP-004": "cbcc6148a91798cfb1a94582dbbba2e4b47c06eed2bc8f5756e32c50f1551886",
    "VAL-CIV-001": "f2a37c17ab25b3a9791889c00c5a510b282133d8f18ab3b9cb0db940f6d92b36",
    "TF-CIV-002": "4e875f58d5257eb2f2acd3b89d9d8d226b2441e5277937ca10edc8c54be1dc3f",
}


def verify_register(parent=HISTORICAL_CSV):
    raw = (ROOT / "archive/PROCEEDINGS_MASTER_REGISTER.csv").read_bytes()
    if parent != HISTORICAL_CSV or hashlib.sha256(raw).hexdigest() != DISPLAY_CSV:
        raise AssertionError("Review the amendment and projection against the original register")
    check(raw.decode("utf-8-sig"), "download")
    rows = source_rows()
    for key, row in rows.items():
        if any(row[f] for f in ("NIG", "Notes", "Primary_Source_Anchor", "Repo_Canonical_Source")):
            raise AssertionError("Restricted register column is populated")
        if key == "WITHHELD" and (row["Open_Reference_Gap"] != "Reserved / Reservado" or
                any(v for f,v in row.items() if f not in ("Master_ID", "Public_Treatment", "Is_Proceeding", "Open_Reference_Gap"))):
            raise AssertionError("Reserved row contains case details")
    return rows


def replay_register(raw):
    # Optional full-history audit. No network, source output or writeback.
    import io
    if hashlib.sha256(raw).hexdigest() != HISTORICAL_CSV:
        raise AssertionError("Original register digest differs")
    original = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    if len(original) != 131:
        raise AssertionError("Historical denominator differs")
    display = list(verify_register().values())
    reserved = 0
    for old, new in zip(original, display, strict=True):
        key = old["Master_ID"]
        if key in REFERENCE_PINS:
            verify_source(key, hashlib.sha256(old["NIG"].encode()).hexdigest())
        if old["Public_Treatment"] == "INTERNAL_ONLY_NOT_SITE_AGGREGATED":
            reserved += 1
            if new["Master_ID"] != "WITHHELD" or any(old[k] != new[k] for k in ("Is_Proceeding","Public_Treatment")):
                raise AssertionError("Reserved count marker changed")
            continue
        for field, value in old.items():
            safe = "" if field in ("Primary_Source_Anchor","Repo_Canonical_Source","Notes") else public_value(field, value)
            if new[field] != safe:
                raise AssertionError("Unrelated public field change")
    if reserved != 1:
        raise AssertionError("Reserved denominator differs")
    previous = {row["Master_ID"]:row for row in original}
    for key, directive in (("LZ-REF-044","No CAEPR proceeding admission or caret"),
                           ("GC-CRI-009","A draft challenge is not a filed act"),
                           ("LZ-JUD-043","Keep distinct"), ("LZ-JUD-043","absent primary proof")):
        if directive not in previous[key]["Notes"]:
            raise AssertionError("Original isolation rule missing")


def verify_source(master_id, digest):
    if master_id not in verify_register() or not digest or REFERENCE_PINS.get(master_id) != digest:
        raise AssertionError("Canonical reference drift for " + master_id)


def contains_reference(text):
    def fold(match):
        ch = match[0]
        category = unicodedata.category(ch)
        if category in {"Cf", "Mn", "Me"}:
            return ""
        if category == "Pd" or ch == "\u2212":
            return "-"
        return ch
    plain = unicodedata.normalize("NFKC", unescape(text))
    # HTML display can drop NUL. Check joined forms in decoded fields too.
    plain = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", plain)
    plain = re.sub(r"[^\x00-\x7f]", fold, plain)
    return NUMBER.search(re.sub(r"\s+", " ", plain))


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
    elif isinstance(obj, (str, int)) and contains_reference(str(obj)):
        raise AssertionError(f"{name} contains a court tracking reference")


def audit():
    verify_register()
    for name in FILES:
        raw = (ROOT / "assets/data" / name).read_text(encoding="utf-8")
        check(raw, name)
        check(json.loads(raw), name)


if __name__ == "__main__":
    audit()
    print("Public tracking checks passed", len(FILES))
