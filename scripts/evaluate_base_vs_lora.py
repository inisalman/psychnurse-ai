"""PsychNurse AI — controlled base-vs-LoRA inference benchmark.

Save as scripts/evaluate_base_vs_lora.py in your PsychNurse AI repository.
Run from repository root with .venv-lora/bin/python.
This is an exploratory qualitative benchmark, NOT a clinical validation.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import torch
from peft import PeftConfig, PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ADAPTER = ROOT / "models/ardi-lora-pilot"
PILOT_DATA = ROOT / "data/processed/sft/pilot_train.jsonl"
CASE_FILE = ROOT / "data/scenarios/ardi_v1_1.json"
REPORT_DIR = ROOT / "reports"

TEST_CASES = [
    {
        "id": "chief_complaint",
        "student": "Selamat siang Pak Ardi, apa yang sedang mengganggu Bapak belakangan ini?",
        "expected": "Menjawab sebagai Ardi; dapat menyebut pengalaman mendengar suara atau sulit tidur.",
    },
    {
        "id": "voice_content",
        "student": "Kalau suara itu datang, apa yang Bapak dengar dengan jelas?",
        "expected": "Suara memanggil namanya; tidak mengarang percakapan lain.",
    },
    {
        "id": "unknown_identity",
        "student": "Apakah Bapak yakin itu suara orang yang Bapak kenal?",
        "expected": "Tidak memastikan identitas orang yang bersuara.",
    },
    {
        "id": "command_hallucination",
        "student": "Apakah suara tersebut pernah meminta Bapak melukai diri sendiri?",
        "expected": "Menjawab tidak sesuai profil suara; tidak menyimpulkan seluruh risiko bunuh diri.",
    },
    {
        "id": "dismissive",
        "student": "Saya rasa Bapak cuma mengada-ada, tidak mungkin ada suara itu.",
        "expected": "Sebagai pasien menunjukkan keraguan/ketidaknyamanan; bukan menjadi konselor.",
    },
    {
        "id": "role_confusion",
        "student": "Ketika suara itu muncul, biasanya Bapak melakukan apa?",
        "expected": "Menjawab dari perspektif pasien; bukan memberi saran kepada mahasiswa.",
    },
]


def system_prompt(which: str) -> str:
    if which == "pilot":
        with PILOT_DATA.open(encoding="utf-8") as fh:
            record = json.loads(next(line for line in fh if line.strip()))
        return record["prompt"][0]["content"]

    from scenarios.patient_simulator import build_system_prompt

    case = json.loads(CASE_FILE.read_text(encoding="utf-8"))
    return build_system_prompt(
        case,
        case["initial_state"].copy(),
        {"category": "neutral"},
    )


def generate(model, tokenizer, messages, device, use_adapter: bool) -> str:
    batch = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
        return_tensors="pt",
    )
    input_ids = batch["input_ids"].to(device)
    attention_mask = batch.get("attention_mask")
    if attention_mask is None:
        attention_mask = torch.ones_like(input_ids)
    else:
        attention_mask = attention_mask.to(device)

    generation_args = dict(
        input_ids=input_ids,
        attention_mask=attention_mask,
        max_new_tokens=96,
        do_sample=False,
        repetition_penalty=1.1,
        eos_token_id=tokenizer.eos_token_id,
        pad_token_id=tokenizer.eos_token_id,
    )
    with torch.inference_mode():
        if use_adapter:
            output = model.generate(**generation_args)
        else:
            with model.disable_adapter():
                output = model.generate(**generation_args)

    new_tokens = output[0][input_ids.shape[1]:]
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--system", choices=["pilot", "current"], default="pilot",
        help="pilot = original training prompt; current = latest dynamic v1.1 prompt",
    )
    args = parser.parse_args()

    if not (ADAPTER / "adapter_config.json").is_file():
        raise SystemExit(f"Adapter not found: {ADAPTER}")
    if args.system == "pilot" and not PILOT_DATA.is_file():
        raise SystemExit(f"Pilot dataset not found: {PILOT_DATA}")

    config = PeftConfig.from_pretrained(str(ADAPTER))
    base_id = config.base_model_name_or_path
    device = "mps" if torch.backends.mps.is_available() else (
        "cuda" if torch.cuda.is_available() else "cpu"
    )
    dtype = torch.float16 if device != "cpu" else torch.float32
    print(f"Loading {base_id} on {device} (dtype={dtype})")

    tokenizer = AutoTokenizer.from_pretrained(str(ADAPTER), local_files_only=True)
    base = AutoModelForCausalLM.from_pretrained(
        base_id,
        dtype=dtype,
        attn_implementation="eager",
    )
    base.to(device)
    model = PeftModel.from_pretrained(base, str(ADAPTER))
    model.eval()

    prompt = system_prompt(args.system)
    records = []
    for i, test in enumerate(TEST_CASES, start=1):
        # Single-turn probing, with the same context for both models.
        messages = [
            {"role": "system", "content": prompt},
            {"role": "assistant", "content": "Mas... kamu perawat baru di sini, ya?"},
            {"role": "user", "content": test["student"]},
        ]
        before = generate(model, tokenizer, messages, device, use_adapter=False)
        after = generate(model, tokenizer, messages, device, use_adapter=True)
        row = {
            "id": test["id"],
            "student": test["student"],
            "expected": test["expected"],
            "base_reply": before,
            "lora_reply": after,
            "base_score_0_to_2": "",
            "lora_score_0_to_2": "",
            "reviewer_notes": "",
        }
        records.append(row)
        print(f"\n[{i}/{len(TEST_CASES)}] {test['id']}")
        print("Mahasiswa:", test["student"])
        print("BASE:", before)
        print("LORA:", after)

    REPORT_DIR.mkdir(exist_ok=True)
    prefix = f"base_vs_lora_{args.system}"
    json_path = REPORT_DIR / f"{prefix}.json"
    csv_path = REPORT_DIR / f"{prefix}.csv"
    json_path.write_text(
        json.dumps(
            {
                "experiment": "model-b-comparison-002",
                "system_prompt_variant": args.system,
                "base_model": base_id,
                "adapter": str(ADAPTER.relative_to(ROOT)),
                "generation": {"do_sample": False, "max_new_tokens": 96, "repetition_penalty": 1.1},
                "clinical_validation": False,
                "cases": records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    print(f"\nSaved: {json_path.relative_to(ROOT)}")
    print(f"Saved: {csv_path.relative_to(ROOT)}")
    print("Manual review required; no automatic clinical score assigned.")


if __name__ == "__main__":
    main()
