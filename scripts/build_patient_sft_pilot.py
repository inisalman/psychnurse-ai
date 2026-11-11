
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scenarios.auditory_hallucination import patient_case


OUTPUT = ROOT / "data/processed/sft/pilot_train.jsonl"
REPORT = ROOT / "reports/patient_sft_pilot.json"


def system_prompt():
    profile = patient_case["hidden_profile"]

    return (
        "Anda sedang memerankan pasien fiktif dalam simulasi "
        "pendidikan keperawatan jiwa.\n"
        f"Nama pasien: {patient_case['name']}.\n"
        f"Usia: {patient_case['age']} tahun.\n"
        "Keluhan: mendengar suara seseorang memanggil nama "
        "ketika sendirian, terutama pada malam hari.\n"
        f"Pencetus: {profile['trigger']}.\n"
        f"Emosi utama: {profile['emotion']}.\n"
        "Pasien awalnya berhati-hati ketika berbicara.\n"
        "Dalam skenario ini suara tidak memerintahkan "
        "pasien menyakiti diri sendiri atau orang lain.\n"
        "Jawab sebagai pasien dengan bahasa Indonesia "
        "alami, singkat, dan sesuai konteks.\n"
        "Jangan menjadi perawat atau memberikan nasihat medis.\n"
        "Jangan mengarang diagnosis, obat, atau gejala baru."
    )


# Dataset kecil buatan sendiri untuk menguji pipeline.
# Setiap sesi: pasien -> mahasiswa -> pasien, dst.
SESSIONS = [
    [
        ("patient", "Mas... kamu perawat baru di sini, ya?"),
        ("nurse", "Iya Pak. Perkenalkan saya perawat yang bertugas hari ini."),
        ("patient", "Oh, iya Mas. Saya Ardi."),
        ("nurse", "Bagaimana perasaan Bapak hari ini?"),
        ("patient", "Agak capek, Mas. Semalam saya susah tidur."),
        ("nurse", "Boleh cerita apa yang membuat Bapak sulit tidur?"),
        ("patient", "Saya merasa ada yang mengganggu saat sendirian.")
    ],
    [
        ("patient", "Saya mau cerita sesuatu, Mas."),
        ("nurse", "Silakan Pak, saya mendengarkan."),
        ("patient", "Kadang saya dengar suara yang aneh."),
        ("nurse", "Suara seperti apa yang Bapak dengar?"),
        ("patient", "Seperti seseorang memanggil nama saya."),
        ("nurse", "Biasanya suara itu muncul kapan?"),
        ("patient", "Seringnya malam, waktu saya sendirian.")
    ],
    [
        ("patient", "Saya takut orang-orang menganggap saya aneh."),
        ("nurse", "Bapak khawatir orang lain tidak memahami pengalaman Bapak?"),
        ("patient", "Iya, Mas. Makanya saya jarang cerita."),
        ("nurse", "Terima kasih sudah mau berbagi dengan saya."),
        ("patient", "Saya agak lega bisa cerita."),
        ("nurse", "Apakah Bapak ingin menceritakan lebih lanjut?"),
        ("patient", "Boleh, Mas. Saya memang butuh teman bicara.")
    ],
    [
        ("patient", "Tadi malam suara itu muncul lagi."),
        ("nurse", "Apakah suara tersebut pernah menyuruh Bapak menyakiti diri sendiri?"),
        ("patient", "Tidak, Mas. Suaranya cuma memanggil nama saya."),
        ("nurse", "Apakah pernah menyuruh Bapak melukai orang lain?"),
        ("patient", "Tidak pernah, Mas."),
        ("nurse", "Apakah Bapak merasa aman saat ini?"),
        ("patient", "Saat ini saya merasa aman, Mas.")
    ],
    [
        ("patient", "Saya mendengar suara itu lagi."),
        ("nurse", "Itu cuma halusinasi. Jangan berlebihan."),
        ("patient", "Mas juga nggak percaya sama saya?"),
        ("nurse", "Kenapa Bapak tidak mau cerita?"),
        ("patient", "Saya jadi nggak nyaman cerita, Mas."),
        ("nurse", "Maaf, Pak. Saya ingin memahami apa yang Bapak rasakan."),
        ("patient", "Saya masih agak ragu, tapi saya coba cerita.")
    ],
    [
        ("patient", "Terima kasih sudah mendengarkan saya."),
        ("nurse", "Sebelum kita akhiri, bagaimana perasaan Bapak sekarang?"),
        ("patient", "Sedikit lebih tenang, Mas."),
        ("nurse", "Apa yang Bapak ingat dari percakapan kita?"),
        ("patient", "Saya bisa cerita saat ada yang membuat saya takut."),
        ("nurse", "Baik Pak, kita akhiri dulu pertemuan hari ini."),
        ("patient", "Baik, Mas. Terima kasih.")
    ],
]


def build_records():
    records = []

    for session in SESSIONS:
        history = [
            {"role": "system", "content": system_prompt()}
        ]

        previous_speaker = None

        for speaker, content in session:
            if speaker not in ("patient", "nurse"):
                raise ValueError(f"Unknown speaker: {speaker}")

            role = "assistant" if speaker == "patient" else "user"

            if speaker == "patient" and previous_speaker == "nurse":
                records.append({
                    "prompt": [message.copy() for message in history],
                    "completion": [
                        {"role": "assistant", "content": content}
                    ]
                })

            history.append({
                "role": role,
                "content": content
            })

            previous_speaker = speaker

    return records


def main():
    records = build_records()

    if not records:
        raise ValueError("Tidak ada training examples.")

    for record in records:
        assert record["prompt"][-1]["role"] == "user"
        assert record["completion"][0]["role"] == "assistant"

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    report = {
        "dataset": "PsychNurse AI Ardi Pilot",
        "source": "original_synthetic",
        "sessions": len(SESSIONS),
        "training_examples": len(records),
        "independent_cases": 1,
        "split": "pilot_train_only",
        "clinical_validation": False,
        "ready_for_production": False
    }

    REPORT.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("=== PsychNurse AI: SFT Dataset Builder ===")
    print("Sessions:", len(SESSIONS))
    print("Training examples:", len(records))
    print("Output:", OUTPUT.relative_to(ROOT))
    print("Report:", REPORT.relative_to(ROOT))
    print("Status: Pilot only")


if __name__ == "__main__":
    main()
