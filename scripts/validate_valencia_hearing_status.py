#!/usr/bin/env python3
"""Lock the public-safe Valencia hearing chronology and reject superseded drift."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "assets/data/valencia-hearing-status-v1.json"

EXPECTED = {
    ("proceeding", "court"): "Juzgado de Primera Instancia nº 27 de Valencia",
    ("proceeding", "number"): "1859/2023-9",
    ("proceeding", "nig"): "",
    ("original_hearing", "date"): "2025-11-06",
    ("original_hearing", "time"): "10:00",
    ("relisted_hearing", "date"): "2027-01-28",
    ("relisted_hearing", "time"): "10:00",
}

REQUIRED = {
    "en/index.html": ("6 November 2025 at 10:00", "28 January 2027 at 10:00"),
    "es/index.html": ("6 de noviembre de 2025 a las 10:00", "28 de enero de 2027 a las 10:00"),
    "en/caixabank-valencia-claim/index.html": (
        "6 November 2025 at 10:00",
        "28 January 2027 at 10:00",
        "N.I.G. <strong>[withheld]</strong>",
        "cancelled flight the evening before",
    ),
    "es/reclamacion-caixabank-valencia/index.html": (
        "6 de noviembre de 2025 a las 10:00",
        "28 de enero de 2027 a las 10:00",
        "N.I.G. <strong>[reservado]</strong>",
        "cancelación de su vuelo la tarde anterior",
    ),
    "en/lender-of-record/index.html": ("6 November 2025 at 10:00", "28 January 2027 at 10:00"),
    "es/acreedor-de-registro/index.html": ("6 de noviembre de 2025 a las 10:00", "28 de enero de 2027 a las 10:00"),
    "assets/caixabank-borja-witness-context-20260816.js": (
        "6 November 2025 at 10:00",
        "28 January 2027 at 10:00",
        "6 de noviembre de 2025 a las 10:00",
        "28 de enero de 2027 a las 10:00",
    ),
    "en/updates/index.html": ("valencia-hearing-chronology-24aug", "28 January 2027 at 10:00"),
    "es/actualizaciones/index.html": ("cronologia-vista-valencia-24ago", "28 de enero de 2027 a las 10:00"),
}

FORBIDDEN_HEARING_DATES = (
    (r"(?<!\d)9 October 2026(?!\d)", "9 October 2026"),
    (r"(?<!\d)9 de octubre de 2026(?!\d)", "9 de octubre de 2026"),
    (r"(?<!\d)9-Oct-2026(?!\d)", "9-Oct-2026"),
    (r"(?<!\d)9 octubre 2026(?!\d)", "9 octubre 2026"),
)
FORBIDDEN_GLOBAL_IDENTIFIERS = (
    (r"46250-42-1-2023-0057718", "46250-42-1-2023-0057718"),
    (
        r"Juzgado de Primera Instancia e Instrucción nº 27 de Valencia",
        "Juzgado de Primera Instancia e Instrucción nº 27 de Valencia",
    ),
)

TEXT_SUFFIXES = {".html", ".js", ".json", ".md", ".xml", ".yml", ".yaml", ".txt", ".csv"}
SKIP_PARTS = {".git"}


def main() -> int:
    from public_tracking import verify_source, audit
    verify_source("VAL-CIV-001", "f2a37c17ab25b3a9791889c00c5a510b282133d8f18ab3b9cb0db940f6d92b36")
    audit()
    errors: list[str] = []
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    for path, expected in EXPECTED.items():
        actual = data[path[0]][path[1]]
        if actual != expected:
            errors.append(f"data {'.'.join(path)}: expected {expected!r}, got {actual!r}")

    for relative, markers in REQUIRED.items():
        path = ROOT / relative
        if not path.is_file():
            errors.append(f"missing {relative}")
            continue
        text = path.read_text(encoding="utf-8")
        for marker in markers:
            if marker not in text:
                errors.append(f"{relative}: missing {marker!r}")

    # Preserve the exact source check separately. In the readers require the docket and
    # withhold individual tracking numbers, including their formatted forms.
    tracking = re.compile(r"(?<![0-9])\d{5}[ .-]?\d{2}[ .-]?\d[ .-]?(?:19|20)\d{2}[ .-]?\d{7}(?![0-9])")
    for language, claim, master in [
        ("en", "caixabank-valencia-claim", "master-proceedings-register"),
        ("es", "reclamacion-caixabank-valencia", "registro-maestro-procedimientos"),
    ]:
        for route in (claim, master, "dp-1901-2026", "dp-1956-2026"):
            page = ROOT / language / route / "index.html"
            reader = page.read_text(encoding="utf-8")
            if tracking.search(reader) or re.search(r"\bIUP\s+[A-Z]{0,3}\d{7,}", reader, re.I):
                errors.append(f"{language}/{route}: court tracking reference visible")
            if route in (claim, master) and data["proceeding"]["number"] not in reader:
                errors.append(f"{language}/{route}: missing public Valencia docket")

    scanned = 0
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        scanned += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        relative = str(path.relative_to(ROOT))
        for pattern, marker in FORBIDDEN_GLOBAL_IDENTIFIERS:
            if re.search(pattern, text):
                errors.append(f"{path.relative_to(ROOT)}: forbidden superseded marker {marker!r}")
        # A 9 October 2026 date is valid in other matters, including ICALPA's
        # DIP 80 transmission chronology. Reject it on the enumerated Valencia
        # hearing surfaces and wherever a local passage identifies this hearing.
        for pattern, marker in FORBIDDEN_HEARING_DATES:
            for match in re.finditer(pattern, text):
                context = text[max(0, match.start() - 300):match.end() + 300]
                if (relative in REQUIRED or "valencia" in relative.lower()
                    or re.search(r"Valencia|1859/2023-9|46250-42-1-2023-0049579", context, re.I)):
                    errors.append(f"{relative}: forbidden superseded Valencia hearing marker {marker!r}")

    if errors:
        print("FAIL: Valencia hearing chronology")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"PASS: Valencia hearing chronology locked across {scanned} repository text files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
