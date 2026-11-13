from pathlib import Path
import re
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data/external/seadialogues/train.parquet"

data = pd.read_parquet(DATA_PATH)
indonesian = data[data["lang"] == "ind"]

generator_columns = [
    column
    for column in data.columns
    if column.startswith("generated_convo_")
]

print("Total baris:", len(data))
print("Baris Bahasa Indonesia:", len(indonesian))

for column in generator_columns:
    # casefold() membuat [Transition] dan [transition]
    # terbaca sebagai bentuk yang sama.
    text = indonesian[column].fillna("").str.casefold()

    has_marker = (
        text.str.contains("[transition]", regex=False)
        | text.str.contains("[transisi]", regex=False)
    )

    print(
        column,
        "| dialog dengan penanda:",
        int(has_marker.sum()),
    )

    examples = indonesian.loc[has_marker, column].head(2)

    for source_index, dialogue in examples.items():
        normalized = dialogue.casefold()

        positions = [
            normalized.find(marker)
            for marker in ["[transition]", "[transisi]"]
            if marker in normalized
        ]
        position = min(positions)

        start = max(0, position - 80)
        end = min(len(dialogue), position + 100)

        print(f"\nBaris sumber: {source_index}")
        print(repr(dialogue[start:end]))

dialogue = indonesian.loc[
    4001,
    "generated_convo_gpt4omini",
]

cleaned = re.sub(
    r"\[(?:transition|transisi)\]",
    "",
    dialogue,
    flags=re.IGNORECASE,
)



print("\n--- Percobaan satu dialog ---")
print("Karakter sebelum:", len(dialogue))
print("Karakter sesudah:", len(cleaned))
print("Penanda sebelum:", dialogue.casefold().count("[transition]"))
print("Penanda sesudah:", cleaned.casefold().count("[transition]"))

assert "[transition]" not in cleaned.casefold()
assert "[transisi]" not in cleaned.casefold()

print("PASS: penanda tidak ada pada salinan hasil.")

# Kasus sampel ini memiliki tepat satu penanda.
before, marker, after = dialogue.partition("[transition]")

assert marker == "[transition]"
assert cleaned == before + after

print("PASS: teks sebelum dan sesudah penanda tetap utuh.")

# Ambil nama speaker dari metadata baris yang sama.
row = indonesian.loc[4001]
speaker_names = [row["name_1"], row["name_2"]]

pattern = re.compile(
    r"(?m)^\s*("
    + "|".join(re.escape(name) for name in speaker_names)
    + r"):\s*"
)

matches = list(pattern.finditer(cleaned))

assert matches, "Tidak menemukan label speaker."
assert not cleaned[:matches[0].start()].strip(), (
    "Ada teks sebelum speaker pertama; perlu review."
)

turns = []

for index, match in enumerate(matches):
    end = (
        matches[index + 1].start()
        if index + 1 < len(matches)
        else len(cleaned)
    )

    turns.append({
        "speaker": match.group(1),
        "text": cleaned[match.end():end].strip(),
    })

print("Jumlah giliran terdeteksi:", len(turns))

for turn in turns[:3]:
    print("\nSpeaker:", turn["speaker"])
    print("Ucapan:", turn["text"])

# Contoh: Nurul menjadi tokoh yang dimainkan model.
previous_turn = turns[0]
target_turn = turns[1]

assert previous_turn["speaker"] != target_turn["speaker"]

example = {
    "prompt": [
        {
            "role": "system",
            "content": (
                f"Perankan {target_turn['speaker']} "
                "dalam percakapan Bahasa Indonesia."
            ),
        },
        {
            "role": "user",
            "content": previous_turn["text"],
        },
    ],
    "completion": [
        {
            "role": "assistant",
            "content": target_turn["text"],
        },
    ],
}

print("\n--- Contoh format SFT ---")
print(json.dumps(example, ensure_ascii=False, indent=2))

header_pattern = re.compile(
    r"(?m)^[ \t]*([^\n:]{1,80}):[ \t]*"
)

needs_review = []

for source_index, row in indonesian.iterrows():
    dialogue = row["generated_convo_gpt4omini"]

    cleaned = re.sub(
        r"\[(?:transition|transisi)\]",
        "",
        dialogue,
        flags=re.IGNORECASE,
    )

    headers = list(header_pattern.finditer(cleaned))


    expected_names = {
        row["name_1"].strip().casefold(),
        row["name_2"].strip().casefold(),
    }

    detected_names = {
        match.group(1).strip().casefold()
        for match in headers
    }

    issues = []

    if not headers:
        issues.append("tidak_ada_label")

    if headers and cleaned[:headers[0].start()].strip():
        issues.append("teks_sebelum_label")

    if detected_names != expected_names:
        issues.append("nama_tidak_sesuai_metadata")

    if issues:
        needs_review.append({
            "source_index": source_index,
            "issues": issues,
            "expected": sorted(expected_names),
            "detected": sorted(detected_names),
        })

print("\n--- Audit format GPT-4o mini ---")
print("Dialog diperiksa:", len(indonesian))
print("Perlu review:", len(needs_review))

for item in needs_review[:5]:
    print(item)

print("\n--- Pemeriksaan kandidat alias ---")

for item in needs_review:
    print("\nBaris sumber:", item["source_index"])

    for label in item["detected"]:
        candidates = [
            full_name
            for full_name in item["expected"]
            if label == full_name
            or label == full_name.split()[0]
        ]

        print(f"Label {label!r} → kandidat: {candidates}")

        if len(candidates) == 1:
            print("Status: satu kandidat")
        else:
            print("Status: perlu review manual")

print("\n--- Perbandingan format antar-generator ---")

for column in generator_columns:
    flagged = 0

    for _, row in indonesian.iterrows():
        dialogue = re.sub(
            r"\[(?:transition|transisi)\]",
            "",
            row[column],
            flags=re.IGNORECASE,
        )

        headers = list(header_pattern.finditer(dialogue))

        expected = {
            row["name_1"].strip().casefold(),
            row["name_2"].strip().casefold(),
        }

        detected = {
            match.group(1).strip().casefold()
            for match in headers
        }

        has_prefix = (
            bool(headers)
            and bool(dialogue[:headers[0].start()].strip())
        )

        if not headers or has_prefix or detected != expected:
            flagged += 1

    print(f"{column}: {flagged} dari {len(indonesian)} ditandai")


print("\n--- Contoh label Aya ---")

aya_header = re.compile(
    r"(?m)^[ \t]*\*\*([^*\n:]+):\*\*[ \t]*"
)

for source_index in [4000, 4001, 4025]:
    row = indonesian.loc[source_index]
    dialogue = row["generated_convo_aya"]

    labels = [
        match.group(1).strip()
        for match in aya_header.finditer(dialogue)
    ]

    print("\nBaris:", source_index)
    print("Nama metadata:", row["name_1"], "|", row["name_2"])
    print("Label berbeda:", sorted(set(labels)))
    print("Jumlah label terdeteksi:", len(labels))

print("\n--- Percobaan parser Aya ---")

row = indonesian.loc[4001]
raw_dialogue = row["generated_convo_aya"]

cleaned_aya = re.sub(
    r"\[(?:transition|transisi)\]",
    "",
    raw_dialogue,
    flags=re.IGNORECASE,
)

matches = list(aya_header.finditer(cleaned_aya))
assert matches, "Tidak menemukan label speaker Aya."

names = [row["name_1"], row["name_2"]]
aya_turns = []

for index, match in enumerate(matches):
    raw_label = match.group(1).strip()

    # Hilangkan bagian alias dalam kurung untuk pencocokan.
    label = re.sub(
        r"\s*\([^)]*\)\s*$",
        "",
        raw_label,
    ).strip().casefold()

    candidates = [
        name
        for name in names
        if label == name.casefold()
        or label == name.casefold().split()[0]
    ]

    assert len(candidates) == 1, (
        f"Label ambigu atau tidak dikenal: {raw_label}"
    )

    end = (
        matches[index + 1].start()
        if index + 1 < len(matches)
        else len(cleaned_aya)
    )

    utterance = cleaned_aya[match.end():end].strip()
    assert utterance, f"Ucapan kosong: {raw_label}"

    aya_turns.append({
        "raw_label": raw_label,
        "speaker": candidates[0],
        "text": utterance,
    })

print("Teks sebelum label pertama:")
print(repr(cleaned_aya[:matches[0].start()].strip()))

print("Jumlah giliran kandidat:", len(aya_turns))

for turn in aya_turns[:3]:
    print("\nLabel asli:", turn["raw_label"])
    print("Speaker metadata:", turn["speaker"])
    print("Ucapan:", turn["text"])

print("\n--- Kandidat alias dari label Aya ---")

row = indonesian.loc[4002]
dialogue = row["generated_convo_aya"]

declared_aliases = {}

for match in aya_header.finditer(dialogue):
    raw_label = match.group(1).strip()

    declaration = re.fullmatch(
        r"(.+?)\s*\(([^()]+)\)",
        raw_label,
    )

    if declaration:
        full_name = declaration.group(1).strip()
        alias = declaration.group(2).strip()

        # Set menjaga semua nama jika satu alias dideklarasikan dua kali.
        declared_aliases.setdefault(
            alias.casefold(),
            set(),
        ).add(full_name)

print("Nama metadata:", row["name_1"], "|", row["name_2"])

for alias, names in declared_aliases.items():
    print(f"Alias {alias!r} → deklarasi: {sorted(names)}")

print("\n--- Audit alias Aya: 1.000 dialog ---")

fully_mapped = 0
needs_review_aya = []

for source_index, row in indonesian.iterrows():
    dialogue = row["generated_convo_aya"]
    matches = list(aya_header.finditer(dialogue))

    names = [row["name_1"], row["name_2"]]
    name_lookup = {
        name.strip().casefold(): name
        for name in names
    }

    # Satu label bisa punya lebih dari satu kandidat.
    label_candidates = {}

    def add_candidate(label, full_name):
        key = label.strip().casefold()
        label_candidates.setdefault(key, set()).add(full_name)

    for name in names:
        add_candidate(name, name)
        add_candidate(name.split()[0], name)

    # Baca deklarasi seperti "Adin Lestari (A)".
    for match in matches:
        raw_label = match.group(1).strip()

        declaration = re.fullmatch(
            r"(.+?)\s*\(([^()]+)\)",
            raw_label,
        )

        if declaration:
            declared_name = declaration.group(1).strip().casefold()
            alias = declaration.group(2).strip()

            if declared_name in name_lookup:
                add_candidate(alias, name_lookup[declared_name])

    mapped_names = set()
    unresolved = []

    for match in matches:
        raw_label = match.group(1).strip()

        # Pada label lengkap, periksa nama sebelum tanda kurung.
        label = re.sub(
            r"\s*\([^)]*\)\s*$",
            "",
            raw_label,
        ).strip().casefold()

        candidates = label_candidates.get(label, set())

        if len(candidates) == 1:
            mapped_names.update(candidates)
        else:
            unresolved.append(raw_label)

    if matches and not unresolved and mapped_names == set(names):
        fully_mapped += 1
    else:
        needs_review_aya.append({
            "source_index": source_index,
            "unresolved": sorted(set(unresolved)),
            "detected_turns": len(matches),
        })

print("Label terpetakan dengan aturan ini:", fully_mapped)
print("Perlu review:", len(needs_review_aya))

for item in needs_review_aya[:5]:
    print(item)

print("\n--- Deklarasi alias format kedua ---")

declaration_pattern = re.compile(
    r"(?m)^[ \t]*\*\*([^:\n*]+):\s*\(([^)\n]+)\)\*\*"
)

for source_index in [4082, 4110]:
    row = indonesian.loc[source_index]
    dialogue = row["generated_convo_aya"]

    metadata_names = {
        row["name_1"].strip().casefold(),
        row["name_2"].strip().casefold(),
    }

    print("\nBaris:", source_index)

    for match in declaration_pattern.finditer(dialogue):
        alias = match.group(1).strip()
        full_name = match.group(2).strip()

        matches_metadata = (
            full_name.casefold() in metadata_names
        )

        print(
            f"{alias!r} → {full_name!r}",
            "| cocok metadata:", matches_metadata,
        )