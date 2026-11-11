
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel


BASE_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
ADAPTER_PATH = Path("models/ardi-lora-pilot")


class PatientLLM:

    def __init__(self):

        print("Loading PsychNurse AI...")

        if not ADAPTER_PATH.exists():
            raise FileNotFoundError(
                f"Adapter not found: {ADAPTER_PATH}"
            )

        if not (ADAPTER_PATH / "adapter_config.json").exists():
            raise FileNotFoundError(
                "adapter_config.json not found"
            )

        self.device = (
            "mps" if torch.backends.mps.is_available()
            else "cuda" if torch.cuda.is_available()
            else "cpu"
        )

        print("Device:", self.device)

        dtype = (
            torch.float16
            if self.device in ("mps", "cuda")
            else torch.float32
        )

        print("Loading tokenizer...")

        self.tokenizer = AutoTokenizer.from_pretrained(
            BASE_MODEL
        )

        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = (
                self.tokenizer.eos_token
            )

        print("Loading base model...")

        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            dtype=dtype
        )

        print("Loading LoRA adapter...")

        self.model = PeftModel.from_pretrained(
            base_model,
            str(ADAPTER_PATH)
        )

        self.model.to(self.device)
        self.model.eval()

        print("PsychNurse AI ready!")

    def generate_response(
        self,
        messages: list,
        max_new_tokens: int = 120
    ) -> str:

        inputs = self.tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt"
        ).to(self.device)

        with torch.inference_mode():

            outputs = self.model.generate(
                input_ids=inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                repetition_penalty=1.1,
                pad_token_id=self.tokenizer.eos_token_id
            )

        new_tokens = outputs[
            0, inputs.shape[-1]:
        ]

        response = self.tokenizer.decode(
            new_tokens,
            skip_special_tokens=True
        )

        return response.strip()
