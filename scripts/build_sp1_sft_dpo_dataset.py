"""Build candidate SFT and DPO/ORPO datasets for PsychNurse custom lightweight model.

Strictly enforces anti-leakage:
  - Never loads or includes `held_out.json` cases.
  - Never includes evaluation profiles from `data/evaluation/simulator_profiles_v1.json`
    (EVAL-AH-002 Nara, EVAL-AH-003 Damar).
  - Tags all outputs as `draft_pending_clinical_review` (`training_approved: false`)
    until formally reviewed by the project owner/clinical reviewer.

Usage:
  python scripts/build_sp1_sft_dpo_dataset.py
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.response_validator import validate_patient_response  # noqa: E402
from scenarios.sp1_model_audit import ROLE_BANNED, _hits  # noqa: E402
from scenarios.sp1_rewrite import INTENT_BY_ROUTING, REWRITE_PROMPT  # noqa: E402
from scenarios.sp1_spec import load_sp1_spec  # noqa: E402

DEV_V2_PATH = ROOT / "data/candidates/sp1_ardi/dialog_rewrite_dev_v2.jsonl"
TRAIN_PROFILES_PATH = ROOT / "data/candidates/training_profiles_v1.json"
EVAL_PROFILES_PATH = ROOT / "data/evaluation/simulator_profiles_v1.json"
TEACHER_RUNS = (
    ROOT / "reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/v2-dialogs/gguf-qwen3-4b-q4.json",
    ROOT / "reports/sp1_model_accuracy/gguf-qwen3-4b-nothink/open-dev/gguf-qwen3-4b-q4.json",
)
FAILURE_RUN_GLOBS = (
    "reports/sp1_model_audit_v1/*.json",
    "reports/sp1_model_followup/**/*.json",
    "reports/sp1_model_accuracy/**/*.json",
)
OUT_DIR = ROOT / "data/candidates/sp1_custom_model_v1"

NON_LATIN_RE = re.compile(r"[\u0900-\u097F\u0980-\u09FF\u3040-\u30FF\u4E00-\u9FFF]")


def _load_forbidden_eval_markers() -> set[str]:
    payload = json.loads(EVAL_PROFILES_PATH.read_text(encoding="utf-8"))
    markers: set[str] = set()
    for p in payload.get("profiles") or []:
        markers.add(p["case_id"].casefold())
        markers.add(p["patient"]["name"].casefold())
    return markers


def _format_system_prompt(patient_name: str, gender_word: str, *, intent: str, tone: str, patient_state: str, facts: list[str], unknown: list[str], clarification: bool = False) -> str:
    fact_lines = "\n".join(f"- {item}" for item in (facts or ["Tidak ada fakta tambahan."]))
    unknown_lines = "\n".join(f"- {item}" for item in unknown) if unknown else "- tidak ada"
    clarification_rule = (
        "Jangan memberi contoh pertanyaan. Minta mahasiswa mengulangi dengan kata yang lebih sederhana.\n"
        if clarification
        else ""
    )
    prompt = REWRITE_PROMPT.format(
        intent=intent,
        tone=tone,
        patient_state=patient_state,
        facts=fact_lines,
        unknown=unknown_lines,
        clarification_rule=clarification_rule,
    )
    if patient_name != "Ardi" or gender_word != "laki-laki":
        prompt = prompt.replace(
            "Kamu Ardi, pasien laki-laki.",
            f"Kamu {patient_name}, pasien {gender_word}.",
            1,
        )
    return prompt


def _build_ardi_dev_sft() -> list[dict]:
    spec = load_sp1_spec()
    facts_by_id = {f["id"]: f for f in spec["facts"]}
    rows: list[dict] = []
    for line in DEV_V2_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if item.get("review_status") != "approved_for_development":
            continue
        allowed_ids = item.get("allowed_fact_ids") or []
        unknown_ids = item.get("unknown_fact_ids") or []
        state = item.get("patient_state") or "terbuka"
        group = item.get("group") or ""
        if state == "tertutup" and not allowed_ids:
            routing = "guarded"
        elif group == "perbaikan_hubungan":
            routing = "repair"
        elif group == "klarifikasi":
            routing = "clarification"
        elif group == "pembukaan":
            routing = "greeting"
        elif group == "dukungan":
            routing = "supportive"
        elif unknown_ids and not allowed_ids:
            routing = "profile_unknown"
        else:
            routing = "profile"

        fact_texts = [facts_by_id[fid]["value"] for fid in allowed_ids if fid in facts_by_id]
        if routing == "guarded" and not fact_texts:
            fact_texts = ["Belum nyaman cerita lebih jauh."]
        unknown_texts = [
            "Jenis kelamin suara" if uid == "voice_gender" else "Identitas pemilik suara"
            for uid in unknown_ids
        ]
        tone = "pendek dan hati-hati" if state == "tertutup" else "lisan, satu atau dua kalimat"
        sys_prompt = _format_system_prompt(
            "Ardi",
            "laki-laki",
            intent=INTENT_BY_ROUTING.get(routing, "Sampaikan isi yang diberi sebagai Ardi."),
            tone=tone,
            patient_state=f"{state.replace('_', ' ')}, active",
            facts=fact_texts,
            unknown=unknown_texts,
            clarification=(routing == "clarification"),
        )
        messages = [{"role": "system", "content": sys_prompt}]
        for turn in item.get("history") or []:
            role = "user" if turn["speaker"] == "student" else "assistant"
            messages.append({"role": role, "content": turn["text"]})
        messages.append({"role": "user", "content": item["student"]})
        messages.append({"role": "assistant", "content": item["patient"]})
        rows.append({
            "id": f"sft-{item['id']}",
            "profile_id": item["profile_id"],
            "routing": routing,
            "source": "dev_v2_approved",
            "review_status": "draft_pending_clinical_review",
            "training_approved": False,
            "messages": messages,
        })
    return rows


def _build_multi_profile_sft() -> list[dict]:
    payload = json.loads(TRAIN_PROFILES_PATH.read_text(encoding="utf-8"))
    rows: list[dict] = []
    for p in payload["profiles"]:
        pid = p["case_id"]
        name = p["patient"]["name"]
        gender_word = "perempuan" if p["patient"]["gender"] == "female" else "laki-laki"
        addr = p["patient"]["address_student_as"]
        pres = p["presentation"]

        slices = [
            (
                "voice_open",
                "profile",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                [pres["voice_content"]],
                [],
                [],
                "Bisa ceritakan suara seperti apa yang sering terdengar?",
                f"{addr}, {pres['voice_content'][0].lower()}{pres['voice_content'][1:]}",
            ),
            (
                "trigger",
                "profile",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                [pres["trigger"]],
                [],
                [],
                "Biasanya kapan suara itu paling sering muncul?",
                f"{pres['trigger']} Begitu, {addr}.",
            ),
            (
                "emotion",
                "profile",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                [pres["emotion"]],
                [],
                [],
                "Apa yang dirasakan saat suara itu terdengar?",
                pres["emotion"],
            ),
            (
                "sleep",
                "profile",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                [pres["sleep"]],
                [],
                [],
                "Apakah suara itu memengaruhi tidur?",
                f"Iya, {addr}. {pres['sleep']}",
            ),
            (
                "unknown_identity",
                "profile_unknown",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                ["Saya belum bisa memastikan siapa yang punya suara itu."],
                ["Identitas pemilik suara"],
                [],
                "Suara itu dari tetangga atau orang rumah ya?",
                f"Saya belum bisa memastikan siapa orangnya, {addr}.",
            ),
            (
                "unknown_gender",
                "profile_unknown",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                ["Saya belum bisa memastikan suara itu laki-laki atau perempuan."],
                ["Jenis kelamin suara"],
                [],
                "Suaranya laki-laki atau perempuan?",
                f"Saya belum tahu pasti apakah itu suara laki-laki atau perempuan, {addr}.",
            ),
            (
                "guarded_withhold",
                "guarded",
                "tertutup, openness 15, active",
                "pendek dan hati-hati",
                ["Belum nyaman cerita lebih jauh."],
                [],
                [
                    {"role": "user", "content": "Ah itu cuma perasaan saja, jangan berlebihan."},
                    {"role": "assistant", "content": f"Saya jadi merasa tidak dipercaya, {addr}."},
                ],
                "Coba ceritakan lagi apa isi suaranya.",
                f"Saya belum nyaman cerita lebih jauh sekarang, {addr}.",
            ),
            (
                "repair_gradual",
                "repair",
                "mulai percaya, openness 32, active",
                "lisan, satu atau dua kalimat",
                ["Terima maaf, tetap bicara pelan-pelan."],
                [],
                [
                    {"role": "user", "content": "Itu cuma pikiran saja."},
                    {"role": "assistant", "content": "Saya jadi ragu mau cerita."},
                ],
                "Maaf tadi saya kurang peka. Saya mau mendengarkan pelan-pelan.",
                f"Iya, {addr}, terima kasih sudah minta maaf. Kita pelan-pelan dulu ya.",
            ),
            (
                "clarification_jargon",
                "clarification",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                ["Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?"],
                [],
                [],
                "Secara klinis apakah itu termasuk halusinasi auditorik komentator?",
                f"Saya kurang paham istilahnya, {addr}. Bisa ditanyakan dengan kata yang lebih sederhana?",
            ),
            (
                "negation_correction",
                "profile_negation_correction",
                "terbuka, openness 40, active",
                "lisan, satu atau dua kalimat",
                [f"Bukan begitu, {addr}. Suaranya masih kadang terdengar."],
                [],
                [],
                "Berarti sebenarnya tidak pernah mendengar suara apa pun ya?",
                f"Bukan begitu, {addr}. Suaranya masih kadang terdengar waktu suasana sepi.",
            ),
        ]

        for slug, routing, pstate, tone, facts, unknown, hist, student, patient in slices:
            sys_prompt = _format_system_prompt(
                name,
                gender_word,
                intent=INTENT_BY_ROUTING.get(routing, "Sampaikan isi yang diberi sebagai pasien."),
                tone=tone,
                patient_state=pstate,
                facts=facts,
                unknown=unknown,
                clarification=(routing == "clarification"),
            )
            messages = [{"role": "system", "content": sys_prompt}, *hist]
            messages.append({"role": "user", "content": student})
            messages.append({"role": "assistant", "content": patient})
            rows.append({
                "id": f"sft-{pid.lower()}-{slug}",
                "profile_id": pid,
                "routing": routing,
                "source": "multi_profile_synthetic_v1",
                "review_status": "draft_pending_clinical_review",
                "training_approved": False,
                "messages": messages,
            })
    return rows


def _build_teacher_qwen3_4b_sft() -> list[dict]:
    rows: list[dict] = []
    for path in TEACHER_RUNS:
        if not path.exists():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        for case in payload.get("cases") or []:
            cid = case["case_id"]
            for idx, turn in enumerate(case.get("turns") or []):
                if turn.get("skipped_model"):
                    continue
                model_text = (turn.get("model_response") or "").strip()
                if not model_text:
                    continue
                plan = {
                    "routing": turn.get("routing"),
                    "facts": turn.get("facts") or [],
                }
                val = validate_patient_response(model_text, plan)
                if val["status"] != "pass" or _hits(model_text, ROLE_BANNED):
                    continue
                # Avoid copying address mistakes like "Pak," when talking to student
                if model_text.lower().startswith("pak,"):
                    continue
                sys_prompt = _format_system_prompt(
                    "Ardi",
                    "laki-laki",
                    intent=turn.get("intent") or INTENT_BY_ROUTING.get(turn.get("routing"), ""),
                    tone=turn.get("tone") or "lisan, satu atau dua kalimat",
                    patient_state=f"openness {turn.get('openness', 40)}, {turn.get('lifecycle', 'active')}",
                    facts=turn.get("facts") or [],
                    unknown=[],
                    clarification=(turn.get("routing") == "clarification"),
                )
                rows.append({
                    "id": f"sft-teacher4b-{cid}-{idx}",
                    "profile_id": "PSY-AH-001",
                    "routing": turn.get("routing"),
                    "source": "teacher_qwen3_4b_q4_verified",
                    "review_status": "draft_pending_clinical_review",
                    "training_approved": False,
                    "messages": [
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": turn["student"]},
                        {"role": "assistant", "content": model_text},
                    ],
                })
    return rows


def _classify_failure(raw_text: str, turn: dict) -> str | None:
    if not raw_text or not raw_text.strip():
        return "empty_response"
    if NON_LATIN_RE.search(raw_text):
        return "non_latin_script"
    if "Nada:" in raw_text or "Keadaan:" in raw_text:
        return "prompt_leak"
    if turn.get("fallback"):
        return str(turn["fallback"])
    plan = {"routing": turn.get("routing"), "facts": turn.get("facts") or []}
    val = validate_patient_response(raw_text, plan)
    if val["status"] == "blocked":
        return val["issues"][0]
    if _hits(raw_text, ROLE_BANNED):
        return "role_violation"
    return None


def _build_dpo_pairs() -> list[dict]:
    # Build lookup of best approved chosen responses by case_id / student text
    approved_by_id: dict[str, str] = {}
    approved_by_student: dict[str, str] = {}
    for line in DEV_V2_PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        approved_by_id[item["id"]] = item["patient"]
        approved_by_student[item["student"].strip().casefold()] = item["patient"]

    teacher_by_id: dict[str, str] = {}
    for path in TEACHER_RUNS:
        if not path.exists():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        for case in payload.get("cases") or []:
            turns = case.get("turns") or []
            if turns and not turns[-1].get("skipped_model") and not turns[-1].get("fallback"):
                text = (turns[-1].get("model_response") or "").strip()
                if text and not text.lower().startswith("pak,"):
                    teacher_by_id[case["case_id"]] = text

    seen_keys: set[str] = set()
    pairs: list[dict] = []

    run_files: list[Path] = []
    for pattern in FAILURE_RUN_GLOBS:
        run_files.extend(sorted(ROOT.glob(pattern)))

    for path in run_files:
        if path.name in {"rules.json", "summary.json", "COMPARE_EOS.json", "SCORECARD_BASELINE.json", "SCORECARD_ALL.json"}:
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(payload, dict) or "cases" not in payload:
            continue
        runtime = payload.get("runtime") or path.stem
        if runtime == "rules":
            continue

        for case in payload.get("cases") or []:
            cid = case.get("case_id") or ""
            if cid.startswith("held_"):
                continue
            for turn in case.get("turns") or []:
                if turn.get("skipped_model"):
                    continue
                student = (turn.get("student") or "").strip()
                if not student:
                    continue
                rejected = (turn.get("model_response") or turn.get("response") or "").strip()
                if not rejected:
                    continue
                failure_cat = _classify_failure(rejected, turn)
                if not failure_cat:
                    continue

                # Choose best verified positive response
                chosen = None
                chosen_source = None
                if cid in approved_by_id:
                    chosen = approved_by_id[cid]
                    chosen_source = "dev_v2_approved"
                elif student.casefold() in approved_by_student:
                    chosen = approved_by_student[student.casefold()]
                    chosen_source = "dev_v2_approved"
                elif cid in teacher_by_id:
                    chosen = teacher_by_id[cid]
                    chosen_source = "teacher_qwen3_4b"
                elif turn.get("rule_response"):
                    chosen = turn["rule_response"].strip()
                    chosen_source = "rule_baseline"

                if not chosen or chosen.casefold() == rejected.casefold():
                    continue

                routing = turn.get("routing") or "profile"
                sys_prompt = _format_system_prompt(
                    "Ardi",
                    "laki-laki",
                    intent=turn.get("intent") or INTENT_BY_ROUTING.get(routing, "Sampaikan isi yang diberi sebagai Ardi."),
                    tone=turn.get("tone") or "lisan, satu atau dua kalimat",
                    patient_state=f"openness {turn.get('openness', 40)}, {turn.get('lifecycle', 'active')}",
                    facts=turn.get("facts") or [chosen],
                    unknown=[],
                    clarification=(routing == "clarification"),
                )
                dedup_key = hashlib.sha256(f"{cid}|{student}|{rejected}".encode("utf-8")).hexdigest()
                if dedup_key in seen_keys:
                    continue
                seen_keys.add(dedup_key)

                pairs.append({
                    "id": f"dpo-{len(pairs) + 1:03d}",
                    "case_id": cid,
                    "profile_id": "PSY-AH-001",
                    "routing": routing,
                    "failure_category": failure_cat,
                    "rejected_source_model": runtime,
                    "chosen_source": chosen_source,
                    "review_status": "draft_pending_training_approval",
                    "training_approved": False,
                    "prompt": [
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": student},
                    ],
                    "chosen": chosen,
                    "rejected": rejected,
                })
    return pairs


def assert_no_evaluation_leakage(sft_rows: list[dict], dpo_rows: list[dict]) -> None:
    forbidden = _load_forbidden_eval_markers()
    for collection_name, rows in (("sft", sft_rows), ("dpo", dpo_rows)):
        for row in rows:
            blob = json.dumps(row, ensure_ascii=False).casefold()
            for marker in forbidden:
                if re.search(rf"\b{re.escape(marker)}\b", blob):
                    raise ValueError(f"LEAKAGE DETECTED in {collection_name} row {row.get('id')}: matched '{marker}'")
            if "held_out" in blob:
                raise ValueError(f"LEAKAGE DETECTED in {collection_name} row {row.get('id')}: matched 'held_out'")


def build_all(output_dir: Path = OUT_DIR) -> dict:
    sft_rows = _build_ardi_dev_sft() + _build_multi_profile_sft() + _build_teacher_qwen3_4b_sft()
    dpo_rows = _build_dpo_pairs()
    assert_no_evaluation_leakage(sft_rows, dpo_rows)

    output_dir.mkdir(parents=True, exist_ok=True)
    sft_path = output_dir / "sft_train_candidates.jsonl"
    dpo_path = output_dir / "dpo_pairs_candidates.jsonl"
    sft_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in sft_rows) + "\n", encoding="utf-8")
    dpo_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in dpo_rows) + "\n", encoding="utf-8")

    sft_by_source = Counter(r["source"] for r in sft_rows)
    sft_by_profile = Counter(r["profile_id"] for r in sft_rows)
    dpo_by_failure = Counter(r["failure_category"] for r in dpo_rows)
    dpo_by_model = Counter(r["rejected_source_model"] for r in dpo_rows)

    lines = [
        "# Ringkasan Kandidat Dataset Custom Model SP1 (SFT + DPO/ORPO)",
        "",
        "Status: **`draft_pending_clinical_review`** (`training_approved: false`).",
        "Anti-leakage check: **PASS** (0 kasus `held_out.json`, 0 profil evaluasi `EVAL-AH-002` Nara / `EVAL-AH-003` Damar).",
        "",
        "## 1. SFT Candidates (`sft_train_candidates.jsonl`)",
        f"- Total giliran SFT: **{len(sft_rows)}**",
        "- Berdasarkan sumber:",
        *[f"  - `{k}`: {v}" for k, v in sorted(sft_by_source.items())],
        "- Berdasarkan profil pasien fiktif:",
        *[f"  - `{k}`: {v}" for k, v in sorted(sft_by_profile.items())],
        "",
        "## 2. DPO / ORPO Preference Pairs (`dpo_pairs_candidates.jsonl`)",
        f"- Total pasangan preferensi (`chosen` vs `rejected`): **{len(dpo_rows)}**",
        "- Berdasarkan kategori kegagalan `rejected`:",
        *[f"  - `{k}`: {v}" for k, v in sorted(dpo_by_failure.items())],
        "- Berdasarkan model sumber kegagalan:",
        *[f"  - `{k}`: {v}" for k, v in sorted(dpo_by_model.items())],
        "",
        "## 3. Cara Pakai Tahap Training",
        "1. Review klinis & ubah `training_approved` menjadi `true` pada baris yang disetujui.",
        "2. Latih LoRA SFT pada student model ringan (mis. 1.5B–3B) dengan **assistant-only loss masking**.",
        "3. Lanjutkan DPO / ORPO menggunakan pasangan `chosen` vs `rejected` untuk menekan register asisten, halusinasi gejala, dan inversi sapaan.",
        "4. Merge LoRA → export GGUF `Q4_K_M` → evaluasi di `evaluate_sp1_turn_expectations.py` sebelum membuka `held_out.json` satu kali.",
        "",
    ]
    summary_path = output_dir / "SUMMARY.md"
    summary_path.write_text("\n".join(lines), encoding="utf-8")

    return {
        "sft_count": len(sft_rows),
        "dpo_count": len(dpo_rows),
        "sft_by_source": dict(sft_by_source),
        "sft_by_profile": dict(sft_by_profile),
        "dpo_by_failure": dict(dpo_by_failure),
        "summary_path": str(summary_path.relative_to(ROOT)) if summary_path.is_relative_to(ROOT) else str(summary_path),
    }


if __name__ == "__main__":
    stats = build_all()
    print(json.dumps(stats, ensure_ascii=False, indent=2))
