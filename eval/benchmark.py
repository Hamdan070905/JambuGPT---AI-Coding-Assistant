# eval/benchmark.py
# ─────────────────────────────────────────────
# WEEK 4 — Evaluation & Benchmarking
# Compare JambuGPT vs baseline on coding tasks
# Run: python eval/benchmark.py
# ─────────────────────────────────────────────

import sys
import os
import json
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.llm import call_ollama, build_messages

# ── TEST DATASET ──────────────────────────────
CODING_TESTS = [
    {
        "id": "debug_001",
        "category": "debugging",
        "difficulty": "easy",
        "question": "Fix this Python bug: def divide(a, b): return a / b  — crashes when b is 0",
        "must_contain": ["ZeroDivisionError", "try", "except"],
        "must_have_code": True
    },
    {
        "id": "explain_001",
        "category": "explanation",
        "difficulty": "medium",
        "question": "Explain the difference between == and 'is' in Python with examples",
        "must_contain": ["identity", "equality"],
        "must_have_code": True
    },
    {
        "id": "arch_001",
        "category": "architecture",
        "difficulty": "hard",
        "question": "Design a rate limiter for an API that allows 100 requests per minute per user",
        "must_contain": ["token bucket", "sliding window", "Redis"],
        "must_have_code": False
    },
    {
        "id": "optimize_001",
        "category": "optimization",
        "difficulty": "medium",
        "question": "This function is slow: [x*2 for x in range(1000000) if x % 2 == 0]. How to optimize?",
        "must_contain": ["generator", "memory"],
        "must_have_code": True
    },
    {
        "id": "security_001",
        "category": "security",
        "difficulty": "hard",
        "question": "What are the top 3 security vulnerabilities in this Flask app: app.run(debug=True, host='0.0.0.0')",
        "must_contain": ["debug", "SQL injection", "CORS"],
        "must_have_code": False
    }
]


# ── SCORING ───────────────────────────────────
def score_response(response: str, test: dict) -> dict:
    """Score a response on multiple dimensions."""
    scores = {}

    # 1. Keyword coverage (0-100)
    keywords_found = [k for k in test["must_contain"] if k.lower() in response.lower()]
    scores["keyword_coverage"] = round(len(keywords_found) / len(test["must_contain"]) * 100)

    # 2. Has code block (0 or 100)
    has_code = "```" in response
    if test["must_have_code"]:
        scores["code_present"] = 100 if has_code else 0
    else:
        scores["code_present"] = 100  # not required, always pass

    # 3. Response length (penalize too short or too long)
    word_count = len(response.split())
    if word_count < 50:
        scores["length_quality"] = 30     # too short
    elif word_count > 600:
        scores["length_quality"] = 70     # too verbose
    else:
        scores["length_quality"] = 100    # good length

    # 4. Structure score (uses headers, bullets, etc.)
    structure_signals = ["##", "**", "- ", "1.", "```", "---", "💡"]
    found_signals = sum(1 for s in structure_signals if s in response)
    scores["structure"] = min(100, found_signals * 20)

    # 5. Has Pro Tip (JambuGPT speciality)
    scores["pro_tip"] = 100 if "💡" in response or "pro tip" in response.lower() else 0

    # Overall
    weights = {
        "keyword_coverage": 0.35,
        "code_present":     0.25,
        "length_quality":   0.20,
        "structure":        0.15,
        "pro_tip":          0.05,
    }
    scores["overall"] = round(sum(scores[k] * w for k, w in weights.items()))
    scores["keywords_found"] = keywords_found
    scores["word_count"] = word_count

    return scores


def run_benchmark(verbose: bool = True) -> dict:
    """Run all benchmark tests and return results."""
    results = []
    total_score = 0

    print("🧪 JambuGPT Coding Benchmark")
    print("=" * 50)

    for test in CODING_TESTS:
        print(f"\n📝 [{test['id']}] {test['category'].upper()} — {test['difficulty']}")
        print(f"   Q: {test['question'][:80]}...")

        # Call JambuGPT
        t0 = time.time()
        full_msgs = build_messages([], test["question"])
        result = call_ollama(full_msgs, temperature=0.3)
        elapsed = time.time() - t0

        response = result["content"]
        scores = score_response(response, test)

        if verbose:
            print(f"   ⏱️  Response time: {elapsed:.2f}s")
            print(f"   📊 Keyword coverage: {scores['keyword_coverage']}%")
            print(f"   💻 Code present: {'✅' if scores['code_present'] == 100 else '❌'}")
            print(f"   📏 Word count: {scores['word_count']}")
            print(f"   🏆 SCORE: {scores['overall']}/100")

        total_score += scores["overall"]
        results.append({
            "test_id": test["id"],
            "category": test["category"],
            "difficulty": test["difficulty"],
            "question": test["question"],
            "response_preview": response[:200] + "...",
            "elapsed": round(elapsed, 2),
            "scores": scores
        })

    avg_score = round(total_score / len(CODING_TESTS))

    summary = {
        "model": "JambuGPT (llama3 via Ollama)",
        "tests_run": len(CODING_TESTS),
        "average_score": avg_score,
        "results": results
    }

    print("\n" + "=" * 50)
    print(f"🏆 FINAL SCORE: {avg_score}/100")
    print(f"📊 Tests: {len(CODING_TESTS)}")
    grade = "A" if avg_score >= 90 else "B" if avg_score >= 75 else "C" if avg_score >= 60 else "D"
    print(f"🎓 Grade: {grade}")

    # Category breakdown
    by_category = {}
    for r in results:
        cat = r["category"]
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(r["scores"]["overall"])

    print("\n📈 Category Breakdown:")
    for cat, scores_list in by_category.items():
        avg = round(sum(scores_list) / len(scores_list))
        bar = "█" * (avg // 10) + "░" * (10 - avg // 10)
        print(f"   {cat:<15} {bar} {avg}/100")

    # Save results
    os.makedirs("./eval", exist_ok=True)
    out_path = "./eval/benchmark_results.json"
    with open(out_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n💾 Results saved to {out_path}")

    return summary


if __name__ == "__main__":
    run_benchmark(verbose=True)
