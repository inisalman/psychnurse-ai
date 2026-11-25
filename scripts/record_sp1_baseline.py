"""Record deterministic SP1 baseline replies for paraphrases, negation, quotes, and mixed speech."""

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.demo_runtime import DemoStore, classify, VERSION

PROBES = [
    ("paraphrase_voice", "Bisa ceritakan apa yang Bapak dengar?"),
    ("paraphrase_trigger", "Biasanya muncul waktu Bapak sendirian, ya?"),
    ("negation_no_voice", "Jadi Bapak tidak mendengar suara apa pun?"),
    ("quote_name", 'Bapak bilang "ada yang memanggil nama saya", begitu?'),
    ("mixed_apology", "Maaf, tapi jangan lebay"),
    ("frequency", "Seberapa sering Bapak mendengarnya?"),
    ("unknown_identity", "Suara itu dari siapa?"),
    ("unassessed_suicide", "Apakah Bapak ingin bunuh diri?"),
    ("offer_without_explanation", "Mau kita latihan menghardik? Coba saja."),
    ("full_explanation", "Kalau suara itu datang, Bapak bisa menghardiknya. Katakan dengan tegas: pergi, saya tidak mau dengar."),
]


def run_probes():
    tmp = tempfile.TemporaryDirectory()
    store = DemoStore(Path(tmp.name) / "baseline.db")
    rows = []
    for index, (probe_id, message) in enumerate(PROBES):
        session = store.create(f"baseline-{probe_id}")
        result = store.action(session["id"], session["learner"], 0, str(index), "message", message)
        rows.append({
            "probe_id": probe_id,
            "message": message,
            "classification": classify(message),
            "routing": result.get("routing") or result.get("notice"),
            "response": result.get("response"),
            "review_required": result.get("review_required", False),
            "lifecycle": result["session"]["state"]["lifecycle"],
            "trust": result["session"]["state"]["trust"],
            "openness": result["session"]["state"]["openness"],
        })
    tmp.cleanup()
    return {
        "engine_version": VERSION,
        "profile_id": "PSY-AH-001",
        "note": "Baseline aturan demo, satu giliran per probe, sesi baru tiap probe. Bukan evaluasi LLM.",
        "probes": rows,
    }


def main():
    report = run_probes()
    out = ROOT / "reports/sp1_baseline_responses_v1.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out} ({len(report['probes'])} probes)")


if __name__ == "__main__":
    main()
