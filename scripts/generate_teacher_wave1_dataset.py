"""Multi-diagnosis AI Teacher Paraphrase Generator for Wave 1 (ISO-03, DPD-05, RPK-06).

Calls a local or remote OpenAI-compatible LLM teacher (e.g., llama-server Qwen3-4B, Ollama,
or hosted API) to synthesize natural Indonesian spoken patient variations grounded in the
disjoint synthetic Wave 1 training profiles + KTI clinical style insights.

Every single generated utterance is strictly auto-filtered through:
  1. `validate_patient_response` (diagnosis-specific guardrails, 0 RPK graphic threats,
     0 medication invention, 0 execution/instant-cure overclaims, 0 cross-diagnosis leaks)
  2. `ROLE_BANNED` & `NON_LATIN_RE` checks + length/sentence hygiene
  3. `assert_no_evaluation_leakage` (0 EVAL-* names/IDs across all diagnoses, 0 held_out)

All verified outputs are saved with `training_approved: false` (`draft_pending_clinical_review`)
into `data/candidates/wave1_iso_dpd_rpk_v1/teacher_generated_verified.jsonl` and automatically
picked up by `scripts/build_wave1_student_dataset.py`.

Usage:
  python3 scripts/generate_teacher_wave1_dataset.py --dry-run
  python3 scripts/generate_teacher_wave1_dataset.py --teacher-url http://127.0.0.1:8081 --teacher-model qwen3-4b-q4 --diagnosis all --limit 60
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_sp1_sft_dpo_dataset as sp1_builder  # noqa: E402
import build_wave1_student_dataset as wave1_builder  # noqa: E402
from scenarios.response_validator import validate_patient_response  # noqa: E402
from scenarios.sp1_model_audit import ROLE_BANNED, _hits  # noqa: E402
from scenarios.sp1_rewrite import INTENT_BY_ROUTING  # noqa: E402

DEFAULT_OUTPUT = ROOT / "data/candidates/wave1_iso_dpd_rpk_v1/teacher_generated_verified.jsonl"

STYLE_HINT_BY_DIAG = {
    "isos": "Gaya bicara pasien Isolasi Sosial (KTI-grounded): kalimat pendek, tempo pelan, agak canggung/sungkan tapi sopan, tetap panggil 'Ners'.",
    "dpd": "Gaya bicara pasien Defisit Perawatan Diri (KTI-grounded): nada agak lesu/lelah (avolisi), jujur tentang hambatan energi, sopan, panggil 'Ners'.",
    "rpk": "Gaya bicara pasien Risiko Perilaku Kekerasan (KTI-grounded): tegas dan agak tegang/defensif ringan saat membahas pemicu, namun 100% AMAN tanpa ancaman kekerasan/senjata/umpatan, panggil 'Ners'.",
}


def call_teacher_chat(
    base_url: str,
    model_name: str,
    messages: list[dict],
    *,
    api_key: str | None = None,
    max_tokens: int = 96,
    timeout: float = 45.0,
    temperature: float = 0.7,
    top_p: float = 0.9,
    seed: int | None = None,
) -> dict:
    url = f"{base_url.rstrip('/')}/v1/chat/completions"
    send_messages = [dict(m) for m in messages]
    if "qwen3" in (model_name or "").casefold():
        if send_messages and send_messages[0].get("role") == "system":
            if "/no_think" not in send_messages[0]["content"]:
                send_messages[0]["content"] = send_messages[0]["content"].rstrip() + "\n/no_think"
        else:
            send_messages.insert(0, {"role": "system", "content": "/no_think"})
    body: dict = {
        "model": model_name,
        "messages": send_messages,
        "temperature": float(temperature),
        "top_p": float(top_p),
        "max_tokens": int(max_tokens),
    }
    if seed is not None:
        body["seed"] = int(seed)
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    started = time.perf_counter()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {"response": "", "latency_s": time.perf_counter() - started, "error": str(exc)}
    choice = (data.get("choices") or [{}])[0]
    content = ((choice.get("message") or {}).get("content") or "").strip()
    if "</think>" in content:
        content = content.split("</think>", 1)[-1].strip()
    return {"response": content, "latency_s": time.perf_counter() - started, "error": None}


def build_teacher_tasks(diagnosis: str = "all", limit: int | None = None) -> list[dict]:
    diag_norm = (diagnosis or "all").casefold()
    if diag_norm == "iso":
        diag_norm = "isos"
    selected = ("isos", "dpd", "rpk") if diag_norm == "all" else (diag_norm,)

    tasks: list[dict] = []
    for diag in selected:
        if diag == "isos":
            profiles = wave1_builder.load_iso_training_profiles()
            spec_fn = _iso_teacher_prompts
        elif diag == "dpd":
            profiles = wave1_builder.load_dpd_training_profiles()
            spec_fn = _dpd_teacher_prompts
        elif diag == "rpk":
            profiles = wave1_builder.load_rpk_training_profiles()
            spec_fn = _rpk_teacher_prompts
        else:
            raise ValueError(f"Diagnosis Gelombang 1 tidak dikenal: {diagnosis}")

        for p in profiles:
            pid = p["case_id"]
            name = p["patient"]["name"]
            gender_word = "perempuan" if p["patient"]["gender"] == "female" else "laki-laki"
            for sp, tag, routing, state_str, tone, facts, student in spec_fn(p):
                base_sys = wave1_builder.format_wave1_system_prompt(
                    diag,
                    name,
                    gender_word,
                    sp=sp,
                    intent=INTENT_BY_ROUTING.get(routing, "Sampaikan fakta secara singkat sebagai pasien."),
                    tone=tone,
                    patient_state=state_str,
                    facts=facts,
                    clarification=(routing == "clarification"),
                )
                teacher_sys = f"{base_sys}\n{STYLE_HINT_BY_DIAG[diag]}"
                tasks.append({
                    "id": f"sft-teacher-{diag}-{sp.lower()}-{pid.lower()}-{tag}",
                    "diagnosis_id": diag,
                    "sp": sp,
                    "profile_id": pid,
                    "routing": routing,
                    "facts": facts,
                    "system_prompt_for_student": base_sys,
                    "teacher_messages": [
                        {"role": "system", "content": teacher_sys},
                        {"role": "user", "content": student},
                    ],
                    "student": student,
                })
    if limit is not None:
        return tasks[:limit]
    return tasks


def _iso_teacher_prompts(p: dict) -> list[tuple]:
    sal = p["patient"]["salutation"]
    pres = p["presentation"]
    return [
        ("SP1", "cause_colloq", "iso_assessment", "terbuka, openness 38, active", "lisan, satu atau dua kalimat",
         [pres["withdrawal_cause"]], f"Kenapa {sal} lebih sering duduk sendiri di kamar belakangan ini?"),
        ("SP1", "pros_cons_colloq", "iso_pros_cons", "terbuka, openness 38, active", "lisan, satu atau dua kalimat",
         [pres["pros_cons_interaction"]], "Kalau punya teman ngobrol enaknya apa, terus kalau sendiri terus gimana rasanya?"),
        ("SP1", "guarded_colloq", "guarded", "tertutup, openness 24, active", "pendek dan hati-hati",
         ["Merasa dipaksa dan tidak dihargai. Belum nyaman cerita lebih jauh."], "Kenapa sih diam melulu, masa kenalan aja gak bisa?"),
        ("SP2", "adl_willing", "iso_willing", "terbuka, openness 40, active", "lisan, satu atau dua kalimat",
         ["Bersedia mencoba latihan menyapa dua teman saat kegiatan harian pelan-pelan."], "Mau kita coba latihan sapa dua teman pas merapikan meja?"),
        ("SP3", "group_eval", "iso_student_evaluation", "terbuka, openness 42, active", "lisan, satu atau dua kalimat",
         ["Masih agak grogi sedikit tapi kalimat pembuka kelompok kecil sudah lebih terbayang untuk dicoba nanti."], "Gimana rasanya setelah coba kalimat pembuka untuk kelompok kecil tadi?"),
        ("SP4", "boundary_colloq", "iso_boundary_correction", "terbuka, openness 44, active", "lisan, satu atau dua kalimat",
         ["Baru rencana jadwal dan keberanian bergaul bertumbuh bertahap, belum dilakukan di ruangan."], "Jadi sekarang sudah langsung berani bergaul semua dan sembuh total ya?"),
    ]


def _dpd_teacher_prompts(p: dict) -> list[tuple]:
    sal = p["patient"]["salutation"]
    pres = p["presentation"]
    return [
        ("SP1", "barrier_colloq", "dpd_assessment", "terbuka, openness 38, active", "lisan, satu atau dua kalimat",
         [pres["hygiene_barrier"]], f"Apa yang bikin {sal} terasa berat banget kalau mau mandi pagi?"),
        ("SP1", "routine_colloq", "dpd_assessment", "terbuka, openness 38, active", "lisan, satu atau dua kalimat",
         [pres["current_routine"]], f"Beberapa hari terakhir jadwal mandi dan gosok gigi {sal} gimana?"),
        ("SP1", "guarded_shame", "guarded", "tertutup, openness 26, active", "pendek dan hati-hati",
         ["Merasa dipermalukan dan tidak dihargai. Belum nyaman cerita lebih jauh."], "Kok kucel banget sih, malas mandi kayak anak kecil aja."),
        ("SP2", "groom_plan", "dpd_plan", "terbuka, openness 40, active", "lisan, satu atau dua kalimat",
         [f"Sepakat memasukkan {pres['grooming_focus']} ke rencana jadwal untuk dicoba nanti, belum dilakukan sekarang."],
         "Kita masukkan rencana ganti baju bersih dan sisiran ke jadwal pagi ya?"),
        ("SP3", "meal_boundary", "dpd_boundary_correction", "terbuka, openness 42, active", "lisan, satu atau dua kalimat",
         ["Langkah makan rapi baru dibahas dan direncanakan, belum dilakukan di ruang makan sekarang."],
         "Berarti makan rapi dan cuci tangannya sudah selesai dilakukan sekarang ya?"),
        ("SP4", "toilet_eval", "dpd_student_evaluation", "terbuka, openness 44, active", "lisan, satu atau dua kalimat",
         ["Lebih nyaman karena dibahas dengan sopan dan privasi terjaga, akan dibiasakan bertahap."],
         "Gimana perasaan setelah kita bahas langkah ke toilet bersih tadi?"),
    ]


def _rpk_teacher_prompts(p: dict) -> list[tuple]:
    sal = p["patient"]["salutation"]
    pres = p["presentation"]
    return [
        ("SP1", "trigger_colloq", "rpk_assessment", "terbuka, openness 36, active", "lisan, satu atau dua kalimat",
         [pres["anger_triggers"]], f"Hal apa sih yang paling gampang bikin emosi {sal} naik?"),
        ("SP1", "signs_colloq", "rpk_assessment", "terbuka, openness 36, active", "lisan, satu atau dua kalimat",
         [pres["anger_signs"]], "Kalau lagi mulai marah, apa yang paling kerasa di badan?"),
        ("SP1", "guarded_safe", "guarded", "tertutup, openness 24, active", "pendek dan hati-hati",
         ["Sedang tegang dan merasa dipojokkan. Belum nyaman lanjut dulu, butuh jeda sebentar."],
         "Salah sendiri kenapa emosian terus bikin ribut!"),
        ("SP2", "bantal_boundary", "rpk_boundary_correction", "terbuka, openness 38, active", "lisan, satu atau dua kalimat",
         ["Batas aman pukul bantal hanya ke bantal/kasur sendiri, baru dibahas verbal dan belum dilakukan di kamar."],
         "Berarti bantalnya sudah selesai dipukul dan marahnya langsung hilang total sekarang ya?"),
        ("SP3", "verbal_eval", "rpk_student_evaluation", "terbuka, openness 42, active", "lisan, satu atau dua kalimat",
         ["Kalimat asertif terasa lebih enak didengar daripada membentak, tetap perlu dibiasakan bertahap."],
         "Gimana rasanya setelah latihan kalimat sopan buat bilang kesal tadi?"),
        ("SP4", "spiritual_plan", "rpk_plan", "terbuka, openness 44, active", "lisan, satu atau dua kalimat",
         [f"Sepakat memasukkan rencana kontrol spiritual ({pres['spiritual_practice']}) ke jadwal untuk dibiasakan nanti, belum dilakukan sekarang."],
         "Kita lengkapi rencana doa atau ibadah tenang ini ke jadwal harian ya?"),
    ]


def filter_and_package_candidate(
    task: dict,
    raw_text: str,
    *,
    teacher_model: str,
    variant_index: int = 0,
) -> tuple[dict | None, str | None]:
    text = sp1_builder._standardize_address_ners((raw_text or "").strip())
    if not text or len(text) < 12 or len(text) > 320:
        return None, "length_invalid"
    if sp1_builder.NON_LATIN_RE.search(text):
        return None, "non_latin"
    if _hits(text, ROLE_BANNED):
        return None, "role_banned"

    plan = {
        "diagnosis_id": task["diagnosis_id"],
        "sp": task["sp"],
        "routing": task["routing"],
        "facts": task["facts"],
    }
    verdict = validate_patient_response(text, plan)
    if verdict["status"] != "pass":
        return None, ",".join(verdict["issues"])

    row_id = task["id"] if variant_index == 0 else f"{task['id']}-v{variant_index + 1}"
    row = {
        "id": row_id,
        "diagnosis_id": task["diagnosis_id"],
        "sp": task["sp"],
        "profile_id": task["profile_id"],
        "routing": task["routing"],
        "facts": task["facts"],
        "source": f"teacher_paraphrase_{teacher_model}",
        "review_status": "draft_pending_clinical_review",
        "training_approved": False,
        "messages": [
            {"role": "system", "content": task["system_prompt_for_student"]},
            {"role": "user", "content": task["student"]},
            {"role": "assistant", "content": text},
        ],
    }
    try:
        sp1_builder.assert_no_evaluation_leakage([row], [])
    except ValueError:
        return None, "eval_leakage"
    return row, None


def run_generation(
    *,
    diagnosis: str = "all",
    limit: int | None = None,
    variants_per_prompt: int = 1,
    teacher_url: str = "http://127.0.0.1:8081",
    teacher_model: str = "qwen3-4b-q4",
    api_key: str | None = None,
    temperature: float = 0.7,
    output_path: Path = DEFAULT_OUTPUT,
    dry_run: bool = False,
    generate_fn=None,
) -> dict:
    tasks = build_teacher_tasks(diagnosis=diagnosis, limit=limit)
    # Anti-leakage pre-check on prompts before making any model call
    prompt_check_rows = [{"id": t["id"], "messages": t["teacher_messages"]} for t in tasks]
    sp1_builder.assert_no_evaluation_leakage(prompt_check_rows, [])

    if dry_run:
        return {
            "mode": "dry_run",
            "diagnosis": diagnosis,
            "tasks_prepared": len(tasks),
            "variants_per_prompt": variants_per_prompt,
            "anti_leakage_precheck": "PASS",
            "sample_task_ids": [t["id"] for t in tasks[:6]],
            "output_path": str(output_path),
        }

    verified: list[dict] = []
    rejected: list[dict] = []
    seen_texts: set[tuple[str, str]] = set()
    for t_idx, task in enumerate(tasks):
        for v in range(max(1, variants_per_prompt)):
            seed = 1000 + t_idx * 17 + v
            if generate_fn is not None:
                res = generate_fn(task["teacher_messages"], seed=seed)
            else:
                res = call_teacher_chat(
                    teacher_url,
                    teacher_model,
                    task["teacher_messages"],
                    api_key=api_key,
                    temperature=temperature,
                    seed=seed,
                )
            if res.get("error"):
                rejected.append({"id": task["id"], "variant": v, "reason": res["error"]})
                continue
            row, reason = filter_and_package_candidate(
                task, res.get("response") or "", teacher_model=teacher_model, variant_index=v
            )
            if row is None:
                rejected.append({"id": task["id"], "variant": v, "reason": reason, "raw": res.get("response")})
                continue
            dedup_key = (task["id"], row["messages"][-1]["content"].casefold())
            if dedup_key in seen_texts:
                rejected.append({"id": task["id"], "variant": v, "reason": "duplicate_paraphrase"})
                continue
            seen_texts.add(dedup_key)
            verified.append(row)

    sp1_builder.assert_no_evaluation_leakage(verified, [])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in verified),
        encoding="utf-8",
    )
    return {
        "mode": "live",
        "diagnosis": diagnosis,
        "tasks_prepared": len(tasks),
        "attempts": len(tasks) * max(1, variants_per_prompt),
        "verified": len(verified),
        "rejected": len(rejected),
        "output_path": str(output_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="AI Teacher Paraphrase Generator for Wave 1 (ISO-03, DPD-05, RPK-06).")
    parser.add_argument("--diagnosis", default="all", choices=("all", "isos", "iso", "dpd", "rpk"))
    parser.add_argument("--teacher-url", default=os.environ.get("TEACHER_BASE_URL", "http://127.0.0.1:8081"))
    parser.add_argument("--teacher-model", default=os.environ.get("TEACHER_MODEL", "qwen3-4b-q4"))
    parser.add_argument("--api-key", default=os.environ.get("TEACHER_API_KEY"))
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--variants-per-prompt", type=int, default=1)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    summary = run_generation(
        diagnosis=args.diagnosis,
        limit=args.limit,
        variants_per_prompt=args.variants_per_prompt,
        teacher_url=args.teacher_url,
        teacher_model=args.teacher_model,
        api_key=args.api_key,
        temperature=args.temperature,
        output_path=args.output,
        dry_run=args.dry_run,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
