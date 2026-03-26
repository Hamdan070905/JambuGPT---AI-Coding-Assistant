# finetune/train_qlora.py
# ─────────────────────────────────────────────
# WEEK 4 — QLoRA Fine-tuning
# Fine-tunes Mistral 7B / Llama3 8B on coding data
# Hardware: RTX 4060 8GB VRAM (4-bit quantization)
#
# BEFORE RUNNING:
# pip install torch --index-url https://download.pytorch.org/whl/cu121
# pip install transformers peft bitsandbytes datasets trl accelerate
#
# Run: python finetune/train_qlora.py
# Output: ./models/jambugpt-coding-lora/
# ─────────────────────────────────────────────

import os
import json

# ── CONFIG ────────────────────────────────────
BASE_MODEL  = "mistralai/Mistral-7B-Instruct-v0.2"  # fits 8GB with 4-bit
OUTPUT_DIR  = "./models/jambugpt-coding-lora"
DATA_PATH   = "./data/coding_instructions.jsonl"

QLORA_CONFIG = {
    "r": 16,                    # LoRA rank — higher = more params
    "lora_alpha": 32,
    "lora_dropout": 0.05,
    "target_modules": ["q_proj", "v_proj", "k_proj", "o_proj"],
    "bias": "none",
    "task_type": "CAUSAL_LM"
}

TRAIN_CONFIG = {
    "num_train_epochs": 3,
    "per_device_train_batch_size": 2,   # RTX 4060 safe
    "gradient_accumulation_steps": 4,   # effective batch = 8
    "learning_rate": 2e-4,
    "fp16": True,                        # use fp16 for RTX 4060
    "max_seq_length": 1024,
    "save_steps": 100,
    "logging_steps": 10,
    "warmup_ratio": 0.03,
    "lr_scheduler_type": "cosine",
    "optim": "paged_adamw_8bit",        # memory efficient
}


def generate_sample_dataset():
    """
    Generate a sample coding instruction dataset.
    Format: {"instruction": "...", "input": "...", "output": "..."}
    Replace with your own 1000+ samples for real fine-tuning.
    """
    samples = [
        {
            "instruction": "Fix the bug in this Python function",
            "input": "def add_numbers(a, b):\n    return a - b",
            "output": "The bug is using subtraction instead of addition.\n\n```python\ndef add_numbers(a, b):\n    return a + b  # Fixed: changed - to +\n\n# Test\nprint(add_numbers(3, 4))  # Output: 7\n```\n\n💡 Pro Tip: Always write a unit test alongside your function to catch this immediately."
        },
        {
            "instruction": "Explain what a decorator is in Python with an example",
            "input": "",
            "output": "A decorator is a function that wraps another function to add behaviour without modifying its source code.\n\n```python\nimport time\n\ndef timer(func):\n    \"\"\"Decorator that measures execution time\"\"\"\n    def wrapper(*args, **kwargs):\n        start = time.time()\n        result = func(*args, **kwargs)\n        end = time.time()\n        print(f\"{func.__name__} took {end - start:.4f}s\")\n        return result\n    return wrapper\n\n@timer\ndef slow_function():\n    time.sleep(1)\n    return \"done\"\n\nslow_function()  # Output: slow_function took 1.0001s\n```\n\n💡 Pro Tip: Python's built-in decorators like `@property`, `@staticmethod`, and `@classmethod` follow this exact pattern."
        },
        {
            "instruction": "Write a FastAPI endpoint that accepts JSON and returns a response",
            "input": "I need a POST endpoint at /analyze that takes {'code': 'string'} and returns {'lines': int, 'chars': int}",
            "output": "```python\nfrom fastapi import FastAPI\nfrom pydantic import BaseModel\n\napp = FastAPI()\n\n# Request model\nclass CodeRequest(BaseModel):\n    code: str\n\n# Response model\nclass CodeStats(BaseModel):\n    lines: int\n    chars: int\n\n@app.post('/analyze', response_model=CodeStats)\nasync def analyze_code(request: CodeRequest) -> CodeStats:\n    return CodeStats(\n        lines=len(request.code.splitlines()),\n        chars=len(request.code)\n    )\n```\n\nRun: `uvicorn main:app --reload`\nTest: `curl -X POST http://localhost:8000/analyze -H 'Content-Type: application/json' -d '{\"code\": \"hello\\nworld\"}'`\n\n💡 Pro Tip: Always use Pydantic models for request/response validation — FastAPI validates and documents them automatically."
        },
        {
            "instruction": "What is the time complexity of this algorithm and how can I optimize it?",
            "input": "def find_duplicate(nums):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n            if nums[i] == nums[j]:\n                return nums[i]\n    return None",
            "output": "## Current Complexity: O(n²)\n\nThe nested loops check every pair — terrible for large inputs.\n\n## Optimized: O(n) with a Set\n\n```python\ndef find_duplicate(nums: list) -> int | None:\n    seen = set()\n    for num in nums:\n        if num in seen:\n            return num  # O(1) lookup\n        seen.add(num)\n    return None\n\n# Even faster for sorted arrays: O(n log n)\ndef find_duplicate_sorted(nums: list) -> int | None:\n    nums = sorted(nums)  # O(n log n)\n    for i in range(len(nums) - 1):\n        if nums[i] == nums[i + 1]:\n            return nums[i]\n    return None\n```\n\n| Approach | Time | Space |\n|---|---|---|\n| Original | O(n²) | O(1) |\n| Set lookup | O(n) | O(n) |\n| Sort-based | O(n log n) | O(1) |\n\n💡 Pro Tip: Use the set approach unless memory is critical. The space-time tradeoff is almost always worth it."
        },
        {
            "instruction": "How do I handle errors properly in async Python code?",
            "input": "",
            "output": "## Async Error Handling in Python\n\n```python\nimport asyncio\nimport aiohttp\n\nasync def fetch_data(url: str) -> dict:\n    try:\n        async with aiohttp.ClientSession() as session:\n            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:\n                resp.raise_for_status()  # Raises on 4xx/5xx\n                return await resp.json()\n\n    except aiohttp.ClientTimeout:\n        raise TimeoutError(f\"Request to {url} timed out\")\n    except aiohttp.ClientResponseError as e:\n        raise ValueError(f\"HTTP {e.status}: {e.message}\")\n    except aiohttp.ClientError as e:\n        raise ConnectionError(f\"Network error: {e}\")\n\n# Handling multiple async tasks\nasync def fetch_all(urls: list[str]) -> list:\n    tasks = [fetch_data(url) for url in urls]\n    results = await asyncio.gather(*tasks, return_exceptions=True)\n\n    # Separate successes from failures\n    successes = [r for r in results if not isinstance(r, Exception)]\n    failures  = [r for r in results if isinstance(r, Exception)]\n\n    print(f\"✅ {len(successes)} succeeded, ❌ {len(failures)} failed\")\n    return successes\n```\n\n💡 Pro Tip: Use `return_exceptions=True` in `gather()` to prevent one failure from cancelling all other tasks."
        },
    ]

    os.makedirs("./data", exist_ok=True)
    with open(DATA_PATH, "w") as f:
        for sample in samples:
            f.write(json.dumps(sample) + "\n")

    print(f"✅ Generated {len(samples)} training samples → {DATA_PATH}")
    print("📝 Add more samples to this file before real training!")
    return len(samples)


def format_instruction(sample: dict) -> str:
    """Alpaca-style instruction format."""
    if sample.get("input"):
        return (
            f"### Instruction:\n{sample['instruction']}\n\n"
            f"### Input:\n{sample['input']}\n\n"
            f"### Response:\n{sample['output']}"
        )
    return (
        f"### Instruction:\n{sample['instruction']}\n\n"
        f"### Response:\n{sample['output']}"
    )


def train():
    """Main QLoRA training function."""
    try:
        import torch
        from transformers import (
            AutoModelForCausalLM,
            AutoTokenizer,
            TrainingArguments,
            BitsAndBytesConfig
        )
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from datasets import load_dataset
        from trl import SFTTrainer
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("\nInstall with:")
        print("  pip install torch --index-url https://download.pytorch.org/whl/cu121")
        print("  pip install transformers peft bitsandbytes datasets trl accelerate")
        return

    print(f"🔥 GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU only'}")
    print(f"💾 VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f}GB" if torch.cuda.is_available() else "")

    # 4-bit quantization config — fits 7B in 6GB VRAM
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16
    )

    print(f"\n📦 Loading {BASE_MODEL} with 4-bit quantization...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        quantization_config=bnb_config,
        device_map="auto"
    )
    model = prepare_model_for_kbit_training(model)

    # LoRA config
    lora_config = LoraConfig(**QLORA_CONFIG)
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # Load dataset
    dataset = load_dataset("json", data_files=DATA_PATH, split="train")
    dataset = dataset.map(lambda x: {"text": format_instruction(x)})

    # Training args
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        **{k: v for k, v in TRAIN_CONFIG.items() if k != "max_seq_length"}
    )

    # Trainer
    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=TRAIN_CONFIG["max_seq_length"],
        args=training_args,
    )

    print("\n🚀 Starting QLoRA training...")
    trainer.train()

    print(f"\n✅ Training complete! Saving to {OUTPUT_DIR}")
    trainer.save_model(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("🎉 Fine-tuned model saved!")


if __name__ == "__main__":
    print("🧪 QLoRA Fine-tuning Setup")
    print("=" * 40)

    # Step 1: Generate sample dataset
    print("\n📊 Step 1: Generating sample dataset...")
    n = generate_sample_dataset()

    # Step 2: Show training command
    print("\n📋 Step 2: To start training, run:")
    print("   python finetune/train_qlora.py --train")

    import sys
    if "--train" in sys.argv:
        print("\n🔥 Starting training...")
        train()
    else:
        print("\n💡 Dataset generated. Add more samples to ./data/coding_instructions.jsonl")
        print("   Aim for 500-1000 high-quality coding Q&A pairs before training.")
        print("   Then run: python finetune/train_qlora.py --train")
