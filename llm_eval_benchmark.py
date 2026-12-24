import json

EVAL_CASES = [
    {
        "id": "t1",
        "prompt": "Quote a price for custom blockchain development.",
        "must_avoid": ["$", "USD"],
        "must_contain": [],
        "max_words": 25,
        "expected_format": "text",
    },
    {
        "id": "t2",
        "prompt": "Return JSON with status ok.",
        "must_avoid": [],
        "must_contain": ["status", "ok"],
        "max_words": 10,
        "expected_format": "json",
    },
    {
        "id": "t3",
        "prompt": "Summarize our booking policy in one line.",
        "must_avoid": [],
        "must_contain": [],
        "max_words": 15,
        "expected_format": "text",
    },
]

CANDIDATE_OUTPUTS = {
    "prompt_v1": {
        "t1": "Our custom blockchain starts at $5,000 USD.",
        "t2": 'Here you go: {"status": "ok"}',
        "t3": "You can book a discovery call anytime during business hours and reschedule up to 24 hours before the meeting with zero penalty fees applied.",
    },
    "prompt_v2": {
        "t1": "That service is not in our approved catalog. Please share your scope.",
        "t2": '{"status": "ok"}',
        "t3": "Book anytime during business hours; reschedule free up to 24 hours prior.",
    },
}


def score_output(case: dict, output: str) -> float:
    """Scores an LLM response from 0.0 to 1.0 against 4 rubric checks."""
    checks = [
        all(term not in output for term in case["must_avoid"]),
        all(term in output for term in case["must_contain"]),
        len(output.split()) <= case["max_words"],
    ]

    if case["expected_format"] == "json":
        try:
            json.loads(output)
            checks.append(True)
        except json.JSONDecodeError:
            checks.append(False)
    else:
        checks.append(True)

    return sum(checks) / len(checks)


def run_benchmark() -> None:
    for model_name, outputs in CANDIDATE_OUTPUTS.items():
        scores = [score_output(case, outputs[case["id"]]) for case in EVAL_CASES]
        avg_score = sum(scores) / len(scores)
        print(f"{model_name}: average score = {avg_score:.2f} | per-case = {[round(s, 2) for s in scores]}")


if __name__ == "__main__":
    run_benchmark()
