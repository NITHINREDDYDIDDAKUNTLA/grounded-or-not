# Grounded or Not

Grounded or Not is a small Python command-line checker that compares claims in an AI-generated answer with a supplied reference document. It uses deterministic text rules and the Python standard library; it does not call an external language model or paid API.

## Problem

Answers can include details that a policy document does not support. This project provides a simple way to review sentence-sized claims against the reference and see the evidence used for each verdict.

## Features

- Accepts a reference document and answer as UTF-8 text files.
- Splits answers into candidate claims at sentence endings and semicolons.
- Reports a verdict, explanation, and relevant reference sentence where available.
- Checks content-word matches, numerical facts, and basic negation.
- Recognizes the specific approval wording variation “manager approval is required” as equivalent to “must obtain manager approval.”
- Includes three hand-written examples and automated unit tests.

## Checking algorithm and verdicts

The checker splits the reference into sentences, removes common function words, and compares the remaining claim words with each reference sentence. It requires a minimum word match to consider a sentence relevant. A supported verdict requires all claim content words to appear in the best matching evidence, the numerical facts to match, and negation to be compatible. One explicit normalization handles the approval wording variation listed above.

- **SUPPORTED** — The matching evidence contains the claim’s content words and numbers, and has compatible basic negation.
- **UNSUPPORTED** — No sufficiently related reference statement was found, or related evidence has opposite negation/polarity.
- **UNCERTAIN** — Evidence is related but incomplete, or a numerical fact is missing or differs.

These are heuristic text-matching verdicts, not guarantees of factual accuracy or semantic understanding.

## Project structure

```text
grounded-or-not/
├── grounded_or_not/
│   ├── __init__.py
│   ├── checker.py
│   ├── cli.py
│   └── extraction.py
├── examples/
│   ├── __init__.py
│   └── cases.py
├── tests/
│   └── test_checker.py
├── answer.txt
├── policy.txt
├── pyproject.toml
└── README.md
```

## Requirements and setup

Use Python 3.10 or later. No third-party runtime packages are needed.

1. Install Python 3.10 or later and make sure `python` is available in your terminal. On some Windows installations, use `py` in place of `python`.
2. Open a terminal in the project root.
3. Run the commands below. The project can be used directly from this folder without installation.

## Run the examples

```bash
python -m examples.cases
```

## Run automated tests

```bash
python -m unittest discover -s tests -v
```

## Check custom files with the CLI

Save the reference and answer as UTF-8 text files. Then run:

```bash
python -m grounded_or_not.cli --reference policy.txt --answer answer.txt
```

The same command accepts other file paths. The CLI prints each claim, its verdict and explanation, followed by evidence when available. An installed console command is also configured: `grounded-or-not --reference policy.txt --answer answer.txt`.

## Example output

For the included `policy.txt` and `answer.txt`, output is:

```text
1. [SUPPORTED] Employees can work remotely up to two days each week.
   Explanation: All content words and numerical facts in the claim are present in this reference statement, with compatible polarity.
   Evidence: Employees can work remotely up to two days each week.
2. [SUPPORTED] Manager approval is required.
   Explanation: All content words and numerical facts in the claim are present in this reference statement, with compatible polarity.
   Evidence: Employees must obtain manager approval before working remotely.
3. [UNCERTAIN] Employees receive 20 days of paid annual leave.
   Explanation: The wording is related, but the claim's numerical fact is missing or differs in the cited evidence.
   Evidence: The company provides 15 days of paid annual leave.
```

## Limitations

Deterministic text matching does not reliably understand meaning. It can miss paraphrases beyond the explicit approval wording rule, mistake shared words for evidence, and miss complex negation or context. Sentence splitting may keep multiple claims together, and the current numeric check is based on written digits rather than broader numeric reasoning. Review results against the source document before relying on them.

## Possible future improvements

- Add focused tests and carefully scoped normalization rules for additional common paraphrases.
- Improve splitting of sentences that contain multiple independent claims.
- Add stronger handling for number words, units, and more complex negation while keeping the rules explainable.
- Report omitted policy facts as a separate review aid.
