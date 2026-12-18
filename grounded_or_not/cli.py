"""Command-line interface for Grounded or Not."""

import argparse
from pathlib import Path

from .checker import check_answer


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference document.")
    parser.add_argument("--reference", required=True, help="Path to a UTF-8 reference text file")
    parser.add_argument("--answer", required=True, help="Path to a UTF-8 answer text file")
    args = parser.parse_args()
    reference = Path(args.reference).read_text(encoding="utf-8")
    answer = Path(args.answer).read_text(encoding="utf-8")
    results = check_answer(reference, answer)
    if not results:
        print("No claims found.")
        return
    for index, result in enumerate(results, 1):
        print(f"{index}. [{result.verdict.upper()}] {result.claim}")
        print(f"   Explanation: {result.explanation}")
        for evidence in result.evidence:
            print(f"   Evidence: {evidence}")


if __name__ == "__main__":
    main()
