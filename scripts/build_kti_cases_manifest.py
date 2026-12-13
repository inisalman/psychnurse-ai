"""Validate the kti_cases_v1 reference dataset and write dataset_manifest.json.

usage: python scripts/build_kti_cases_manifest.py [--check]
--check validates only and does not rewrite the manifest.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "evidence" / "kti_cases_v1"
CASE_FILES = ("case.json", "sp_sessions.jsonl", "progress_notes.jsonl", "discussion.json")
PROJECT_CODES = {"HAL-01", "HDR-02", "ISO-03", "WHM-04", "DPD-05", "RPK-06", "RBD-07", None}
PHASES = {"orientasi", "kerja", "terminasi"}
SPEAKERS = {"perawat", "klien"}
# Medical record numbers and similar identifiers must never land in the dataset.
PRIVACY_PATTERNS = [
    (re.compile(r"no\.?\s*(cm|rm|rekam medi[sk])\b", re.I), "nomor rekam medis"),
    (re.compile(r"\b\d{6,}\b"), "deret angka panjang (kemungkinan No.CM/NIK)"),
    (re.compile(r"\b(tanggal|tgl\.?)\s+lahir\b", re.I), "tanggal lahir"),
]

errors: list[str] = []


def err(where: str, msg: str) -> None:
    errors.append(f"{where}: {msg}")


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            err(f"{path.name}:{n}", f"JSON tidak valid ({e})")
    return rows


def check_governance(where: str, rec: dict) -> None:
    if rec.get("training_permission") != "not_cleared":
        err(where, "training_permission harus 'not_cleared'")
    if rec.get("review_status") != "pending_human_review":
        err(where, "review_status harus 'pending_human_review'")
    if not rec.get("source_pages"):
        err(where, "source_pages kosong")


def scan_privacy(where: str, obj) -> None:
    text = json.dumps(obj, ensure_ascii=False)
    for pat, label in PRIVACY_PATTERNS:
        m = pat.search(text)
        if m:
            err(where, f"privasi: {label} -> '{m.group(0)}'")


def main() -> int:
    check_only = "--check" in sys.argv
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    source_ids = {s["source_id"] for s in sources}
    for s in sources:
        if s.get("training_permission") != "not_cleared":
            err(f"sources.json:{s['source_id']}", "training_permission harus 'not_cleared'")

    manifest = {
        "schema_version": "1.0-kti-case-reference",
        "dataset": "kti_cases_v1",
        "purpose": "Referensi kasus nyata (KTI) untuk desain skenario, rubrik, dan evaluasi; bukan data training.",
        "review_status": "pending_human_review",
        "training_permission": "not_cleared",
        "cases": {},
        "totals": Counter(),
        "sp_by_diagnosis": Counter(),
        "turns_by_speaker": Counter(),
    }

    case_dirs = sorted(p for p in ROOT.iterdir() if p.is_dir())
    if not case_dirs:
        err("kti_cases_v1", "tidak ada folder kasus")
    for d in case_dirs:
        cid = d.name
        for f in CASE_FILES:
            if not (d / f).exists():
                err(cid, f"file {f} tidak ada")
        if errors and any(e.startswith(cid) and "tidak ada" in e for e in errors):
            continue

        case = json.loads((d / "case.json").read_text(encoding="utf-8"))
        disc = json.loads((d / "discussion.json").read_text(encoding="utf-8"))
        sps = load_jsonl(d / "sp_sessions.jsonl")
        pns = load_jsonl(d / "progress_notes.jsonl")

        if case.get("case_id") != cid:
            err(f"{cid}/case.json", f"case_id '{case.get('case_id')}' != nama folder")
        if case.get("source_id") not in source_ids:
            err(f"{cid}/case.json", f"source_id '{case.get('source_id')}' tidak ada di sources.json")
        if case.get("primary_diagnosis", {}).get("project_code") not in PROJECT_CODES:
            err(f"{cid}/case.json", "project_code diagnosis utama tidak dikenal")
        check_governance(f"{cid}/case.json", case)
        check_governance(f"{cid}/discussion.json", disc)

        seen_ids = set()
        for rec in sps + pns:
            rid = rec.get("record_id", "?")
            where = f"{cid}/{rid}"
            if rid in seen_ids:
                err(where, "record_id duplikat")
            seen_ids.add(rid)
            if rec.get("case_id") != cid:
                err(where, "case_id tidak cocok")
            if rec.get("project_code") not in PROJECT_CODES:
                err(where, f"project_code tidak dikenal: {rec.get('project_code')}")
            check_governance(where, rec)

        for sp in sps:
            where = f"{cid}/{sp.get('record_id')}"
            if not isinstance(sp.get("sp_number"), int):
                err(where, "sp_number harus integer")
            turns = sp.get("turns") or []
            if not turns:
                err(where, "turns kosong")
            for t in turns:
                if t.get("phase") not in PHASES:
                    err(where, f"phase tidak valid: {t.get('phase')}")
                if t.get("speaker") not in SPEAKERS:
                    err(where, f"speaker tidak valid: {t.get('speaker')}")
                if not (t.get("text") or "").strip():
                    err(where, f"turn {t.get('idx')} teks kosong")
                manifest["turns_by_speaker"][t.get("speaker")] += 1
            manifest["sp_by_diagnosis"][f"{sp.get('diagnosis')}:SP{sp.get('sp_number')}"] += 1

        for pn in pns:
            ev = pn.get("evaluation") or {}
            if not all(k in ev for k in ("S", "O", "A", "P")):
                err(f"{cid}/{pn.get('record_id')}", "evaluation wajib berisi S, O, A, P")

        for name, obj in (("case.json", case), ("discussion.json", disc), ("sp_sessions", sps), ("progress_notes", pns)):
            scan_privacy(f"{cid}/{name}", obj)

        files = {}
        for f in CASE_FILES:
            p = d / f
            count = len(load_jsonl(p)) if f.endswith(".jsonl") else 1
            files[f] = {"count": count, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        manifest["cases"][cid] = {
            "source_id": case.get("source_id"),
            "client": case.get("client", {}).get("initial"),
            "primary_diagnosis": case.get("primary_diagnosis", {}).get("label_kti"),
            "project_code": case.get("primary_diagnosis", {}).get("project_code"),
            "sp_sessions": len(sps),
            "sp_turns": sum(len(s.get("turns") or []) for s in sps),
            "progress_notes": len(pns),
            "files": files,
        }
        manifest["totals"]["cases"] += 1
        manifest["totals"]["sp_sessions"] += len(sps)
        manifest["totals"]["sp_turns"] += sum(len(s.get("turns") or []) for s in sps)
        manifest["totals"]["progress_notes"] += len(pns)

    if errors:
        print(f"GAGAL: {len(errors)} masalah")
        for e in errors:
            print(" -", e)
        return 1

    for k in ("totals", "sp_by_diagnosis", "turns_by_speaker"):
        manifest[k] = dict(sorted(manifest[k].items()))
    if not check_only:
        (ROOT / "dataset_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("OK", json.dumps(manifest["totals"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
