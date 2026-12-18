"""Three hand-written examples: supported, unsupported, and partial."""

CASES = [
    {
        "name": "Supported",
        "reference": "Employees may work remotely up to two days each week.",
        "answer": "Employees may work remotely up to two days each week.",
    },
    {
        "name": "Unsupported",
        "reference": "Employees may work remotely up to two days each week.",
        "answer": "Employees receive a yearly travel allowance.",
    },
    {
        "name": "Partially supported",
        "reference": "Employees may work remotely up to two days each week.",
        "answer": "Employees may work remotely up to two days each week and receive a yearly travel allowance.",
    },
]


if __name__ == "__main__":
    from grounded_or_not import check_answer

    for case in CASES:
        print(f"== {case['name']} ==")
        for result in check_answer(case["reference"], case["answer"]):
            print(f"[{result.verdict.upper()}] {result.claim}")
            print(f"  {result.explanation}")
            for evidence in result.evidence:
                print(f"  Evidence: {evidence}")
