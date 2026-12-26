#!/usr/bin/env python3
"""Validate the bilingual Calificación / RPL 2523 evidence-addressability package."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT_STATE_V2 = "por-derecho.operational-truth.current-state.v2"
UNITARY_CONTROL_ID = "PD-UNITARY-STATE-20260826-01"


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def main() -> int:
    errors: list[str] = []
    es_path = "es/calificacion-rpl-2523-mapa-prueba/index.html"
    en_path = "en/calificacion-rpl-2523-evidence-map/index.html"
    es = read(es_path)
    en = read(en_path)

    required_es = [
        "tres instrumentos de apelación localizados o reportados para cuatro intereses apelantes",
        "Esta es la posición pública de Gil Marer / Por Derecho",
        "no habla por ninguna representación procesal",
        "Cortafuegos de apelación",
        "Alegaciones materialmente excesivas",
        "Dictamen excepcionalmente severo de dos páginas",
        "Circularidad institucional",
        "Adopción judicial selectiva",
        "Posible beneficio para el perímetro Acosta Matos",
        "No localizado no significa inexistente",
        "ACTÚA–GESVALT no se presenta como prueba del recurso",
        "El silencio no se tratará como admisión",
    ]
    required_en = [
        "three located or reported appeal instruments for four appellant interests",
        "This is the public position of Gil Marer / Por Derecho",
        "does not speak for any procedural representative",
        "Appeal firewall",
        "Materially excessive allegations",
        "Exceptionally severe two-page opinion",
        "Institutional circularity",
        "Selected judicial adoption",
        "Possible benefit to the Acosta Matos perimeter",
        "Not located does not mean nonexistent",
        "ACTÚA–GESVALT is not presented as appeal evidence",
        "Silence is not admission",
    ]
    for marker in required_es:
        if marker not in es:
            errors.append(f"{es_path}: missing {marker!r}")
    for marker in required_en:
        if marker not in en:
            errors.append(f"{en_path}: missing {marker!r}")

    for path, body in [(es_path, es), (en_path, en)]:
        if body.count("<tr><td>") != 8:
            errors.append(f"{path}: expected eight party/stage instrument rows")
        for prohibited in ["Carlos Llamas", "Joaquín Ruiz", "Betancor", "Ruiz de Infante"]:
            if prohibited in body:
                errors.append(f"{path}: current/former counsel name leaked: {prohibited!r}")

    data = json.loads(read("assets/data/calificacion-rpl2523-evidence-map-v1.json"))
    if data.get("schema") != "por-derecho.calificacion-rpl2523-evidence-map.v1":
        errors.append("evidence map JSON: unexpected schema")
    if data.get("proceeding", {}).get("appeal_roll") != "RPL 2523/2025":
        errors.append("evidence map JSON: current Calificación roll missing")
    instruments = data.get("instrument_map", [])
    if len(instruments) != 8:
        errors.append("evidence map JSON: expected eight party/stage records")
    appeals = [item for item in instruments if item.get("stage") == "APPEAL"]
    if sum(item.get("instrument_count", 0) for item in appeals) != 3:
        errors.append("evidence map JSON: expected three appeal instruments")
    appeal_interests = {
        name
        for item in appeals
        if item.get("instrument_count")
        for name in item.get("party_interests", [])
    }
    if len(appeal_interests) != 4:
        errors.append("evidence map JSON: expected four appellant interests")
    if len(data.get("five_pillar_map", [])) != 5:
        errors.append("evidence map JSON: expected five investigative pillars")
    if data.get("proof_boundary", {}).get("silence_is_admission") is not False:
        errors.append("evidence map JSON: silence/admission boundary missing")
    # Preserve the historical assertion independently of the current answer.
    old = data.get("superseded_20260824", {})
    if old.get("proceeding", {}).get("later_merits_decision_located") is not False:
        errors.append("evidence map JSON: historical merits state not preserved")
    digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    if digest != "f3afe5f53f16e92bac643dcdae23b6027be410fd4303c0bfef43254b9ca50ad1":
        errors.append("evidence map JSON: review August snapshot against the historical blob")
    if old.get("appeals", [{}, {}, {}])[2].get("evidence_state") != "REPORTED_FILED_SUPPORT_LOCATED":
        errors.append("evidence map JSON: historical LPB status was lost")
    for key in ("proceeding", "current_record"):
        view = data.get(key, {})
        if (view.get("later_merits_decision_located") is not True
                or view.get("decision") != "S1427/2026" or view.get("outcome") != "APPEALS_DISMISSED"):
            errors.append(f"{key}: current merits decision or outcome is missing")
    expected = [
        ("Gil Marer", "2023-10-30", 29),
        ("Pink Canary Services", "2023-10-31", 17),
        ("Luchy Playa Blanca, S.L.U.", "2023-11-02", 17),
    ]
    records = data.get("current_record", {}).get("appeals", [])
    if len(appeals) != 4 or len(records) != 3:
        errors.append("evidence map JSON: expected three distinct appeals and one excluded party")
    for item, record, (party, sent, pages) in zip(appeals, records, expected):
        date = ".".join(reversed(sent.split("-")))
        if (party not in item["party_interests"] or item.get("transmitted_on") != sent
                or item.get("pages") != pages or item.get("evidence_state") != "FILED_COPY_AND_RECEIPT_LOCATED"
                or record[0] != date or record[2] != f"{pages} pp." or date not in en or date not in es):
            errors.append(f"appeal chronology or receipt mismatch for {party}")
    if (len(appeals) < 2 or appeals[1].get("instrument_dated") != "2023-10-30"
            or "Dated 30 October" not in en or "Fechado el 30 de octubre" not in es):
        errors.append("joint appeal: distinguish date of instrument from transmission")
    if any(gap in data.get("finite_open_gaps", []) for gap in (
        "Signed later merits judgment or order", "Exact LPB appeal and principal receipt",
        "Gil principal filing receipt",
    )):
        errors.append("evidence map JSON: stale open gap")
    for content in (en, es, json.dumps(data)):
        if re.search(r"(?<![0-9])20[0-9]{13}(?![0-9])", content):
            errors.append("public map: unexpected filing identifier")

    for path in ["es/index.html", "en/index.html"]:
        body = read(path)
        if body.count('data-calificacion-misuse-thesis="featured"') != 1:
            errors.append(f"{path}: expected one statically rendered homepage thesis block")
    homepage_markers = {
        "es/index.html": [
            "tesis investigativa seria y documental",
            "calificacion-rpl-2523-mapa-prueba/",
        ],
        "en/index.html": [
            "serious, document-based investigative thesis",
            "calificacion-rpl-2523-evidence-map/",
        ],
    }
    for path, markers in homepage_markers.items():
        body = read(path)
        for marker in markers:
            if marker not in body:
                errors.append(f"{path}: missing static strategic marker {marker!r}")

    appeal_markers = {
        "es/concurso-36-2012-ap-seccion-4/index.html": [
            "Tres recursos para cuatro intereses apelantes",
            "calificacion-rpl-2523-mapa-prueba/",
            "No habla colectivamente por las partes apelantes",
        ],
        "en/insolvency-36-2012-ap-section-4/index.html": [
            "Three appeals for four appellant interests",
            "calificacion-rpl-2523-evidence-map/",
            "does not speak collectively for the appellants",
        ],
    }
    for path, markers in appeal_markers.items():
        body = read(path)
        for marker in markers:
            if marker not in body:
                errors.append(f"{path}: missing appellant/instrument control {marker!r}")

    for path in [
        "es/tesis-uso-criminal-procedimiento-calificacion/index.html",
        "en/insolvency-classification-criminal-misuse-thesis/index.html",
    ]:
        body = read(path)
        if "Gil Marer / Por Derecho" not in body:
            errors.append(f"{path}: publisher attribution missing")

    routes = [
        "/es/calificacion-rpl-2523-mapa-prueba/",
        "/en/calificacion-rpl-2523-evidence-map/",
    ]
    for sitemap_path in ["sitemap.xml", "sitemap-calificacion.xml"]:
        sitemap = read(sitemap_path)
        for route in routes:
            if route not in sitemap:
                errors.append(f"{sitemap_path}: missing {route}")
    registry = json.loads(read("assets/data/unitary-route-registry-v1.json"))
    registered = {item.get("path") for item in registry}
    for route in [value.lstrip("/") for value in routes]:
        if route not in registered:
            errors.append(f"unitary route registry: missing {route}")

    current = json.loads(read("ops/CURRENT_STATE.json"))
    if current.get("schema") == CURRENT_STATE_V2:
        routing = current.get("specialist_state_routing") or {}
        if routing.get("unitary_case_and_evidence_state") != "ops/CURRENT_UNITARY_STATE.json":
            errors.append("ops/CURRENT_STATE.json: unitary specialist routing missing")
        if routing.get("expected_control_id") != UNITARY_CONTROL_ID:
            errors.append("ops/CURRENT_STATE.json: unitary control expectation missing")
        if routing.get("expected_status") != "LIVE_VERIFIED":
            errors.append("ops/CURRENT_STATE.json: unitary LIVE_VERIFIED expectation missing")
        unitary = json.loads(read("ops/CURRENT_UNITARY_STATE.json"))
        if unitary.get("control_id") != UNITARY_CONTROL_ID:
            errors.append("ops/CURRENT_UNITARY_STATE.json: control ID mismatch")
        if unitary.get("status") != "LIVE_VERIFIED":
            errors.append("ops/CURRENT_UNITARY_STATE.json: state is not LIVE_VERIFIED")
        if "Specialist case" not in str(current.get("purpose", "")):
            errors.append("ops/CURRENT_STATE.json: specialist-source authority boundary missing")
    else:
        # Historical v1 compatibility only. New current truth must use v2 routing.
        if current.get("calificacion", {}).get("appeal_roll") != "RPL 2523/2025":
            errors.append("ops/CURRENT_STATE.json: current Calificación roll missing")
        if (
            current.get("calificacion", {}).get("instrument_count_rule")
            != "THREE_APPEAL_INSTRUMENTS_FOUR_APPELLANT_INTERESTS"
        ):
            errors.append("ops/CURRENT_STATE.json: appeal denominator rule missing")

    if errors:
        print("CALIFICACION RPL2523 EVIDENCE MAP: FAIL")
        for error in errors:
            print(f" - {error}")
        return 1
    print("CALIFICACION RPL2523 EVIDENCE MAP: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
