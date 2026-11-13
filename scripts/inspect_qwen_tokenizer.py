from pathlib import Path

from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]

tokenizer = AutoTokenizer.from_pretrained(
    ROOT / "models/ardi-lora-pilot",
    local_files_only=True,
)

text = "Saya dengar suara seperti ada orang ngomong sama saya."

token_ids = tokenizer.encode(
    text,
    add_special_tokens=False,
)

print("Teks:", text)
print("Jumlah karakter:", len(text))
print("Jumlah token:", len(token_ids))
print("Token IDs:", token_ids)
print("Potongan token:", tokenizer.convert_ids_to_tokens(token_ids))
print("Decode:", tokenizer.decode(token_ids))

messages = [
    {
        "role": "system",
        "content": "Perankan pasien fiktif. Jawab sebagai pasien.",
    },
    {
        "role": "user",
        "content": "Apa yang sedang Anda rasakan?",
    },
]

formatted = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
)

print("\nPercakapan setelah diformat:")
print(formatted)

training_messages = messages + [
    {
        "role": "assistant",
        "content": "Saya agak gelisah, belakangan susah tidur.",
    }
]

formatted_training = tokenizer.apply_chat_template(
    training_messages,
    tokenize=False,
    add_generation_prompt=False,
)

print("\nContoh lengkap untuk memahami format training:")
print(formatted_training)

prompt_ids = tokenizer.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
)

full_ids = tokenizer.apply_chat_template(
    training_messages,
    tokenize=True,
    add_generation_prompt=False,
)

# Pastikan batas prompt cocok dengan awal percakapan lengkap.
assert full_ids[:len(prompt_ids)] == prompt_ids

labels = full_ids.copy()

# -100 berarti posisi ini diabaikan dalam perhitungan loss.
labels[:len(prompt_ids)] = [-100] * len(prompt_ids)

target_ids = [
    token_id
    for token_id in labels
    if token_id != -100
]

print("\nJumlah token input:", len(full_ids))
print("Token konteks yang diabaikan:", len(prompt_ids))
print("Token target yang dinilai:", len(target_ids))
print("Target hasil decode:", tokenizer.decode(target_ids))