"""Conservative, rule-based comparison of answer claims with a reference."""

from dataclasses import asdict, dataclass
import re

from .extraction import extract_claims

_STOPWORDS = set("""a an the and or but if then of to in on at by for from with
about as is are was were be been being this that these those it its their they
them he she we you i can could may might must should will would do does did
has have had not no never without within into than more less up down under over
per each any all only also both other such""".split())
_NEGATIONS = {"not", "no", "never", "without", "cannot", "can't", "doesn't", "isn't", "aren't", "won't", "mustn't"}
_WORD_RE = re.compile(r"\b[\w]+(?:['’][\w]+)?\b", re.UNICODE)
_NUMBER_RE = re.compile(r"(?<!\w)\d+(?:\.\d+)?%?(?!\w)")
_APPROVAL_REQUIRED_RE = re.compile(
    r"\b(manager\s+)?approval\s+(?:is\s+)?(?:required|needed)\b", re.IGNORECASE
)


def _canonicalize(text: str) -> str:
    """Map a narrowly defined approval paraphrase to its equivalent wording."""
    return _APPROVAL_REQUIRED_RE.sub(
        lambda match: f"must obtain {match.group(1) or ''}approval", text
    )


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    explanation: str
    evidence: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _tokens(text: str) -> set[str]:
    words = {w.casefold().replace("’", "'") for w in _WORD_RE.findall(_canonicalize(text))}
    return {w for w in words if w not in _STOPWORDS and not w.isdigit()}


def _numbers(text: str) -> set[str]:
    return {n.rstrip("%") + ("%" if n.endswith("%") else "") for n in _NUMBER_RE.findall(text)}


def _negated(text: str) -> bool:
    words = {w.casefold().replace("’", "'") for w in _WORD_RE.findall(_canonicalize(text))}
    return bool(words & _NEGATIONS)


def _sentences(reference: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\s*;\s*", reference.strip()) if s.strip()]


def _relatedness(claim_terms: set[str], evidence_terms: set[str]) -> float:
    """Require a substantial match of the claim's content words."""
    if not claim_terms:
        return 0.0
    return len(claim_terms & evidence_terms) / len(claim_terms)


def _verify(claim: str, reference_sentences: list[str]) -> ClaimResult:
    claim_terms = _tokens(claim)
    claim_numbers = _numbers(claim)
    relevant: list[tuple[float, str]] = []
    for sentence in reference_sentences:
        score = _relatedness(claim_terms, _tokens(sentence))
        if score >= 0.4 and len(claim_terms & _tokens(sentence)) >= min(2, len(claim_terms)):
            relevant.append((score, sentence))

    if not relevant:
        return ClaimResult(claim, "unsupported", "No sufficiently related statement was found in the reference.", [])

    evidence = [s for _, s in sorted(relevant, reverse=True)]
    best = evidence[0]
    best_terms = _tokens(best)
    best_numbers = _numbers(best)
    numeric_conflict = bool(claim_numbers - best_numbers)
    polarity_conflict = _negated(claim) != _negated(best)
    covered = len(claim_terms & best_terms) / max(1, len(claim_terms))

    # A related statement with opposite polarity or missing/different numerical
    # facts cannot support the claim. Treat a clear polarity conflict as a
    # contradiction; otherwise leave an incomplete match uncertain.
    if polarity_conflict and covered >= 0.6:
        return ClaimResult(claim, "unsupported", "The reference gives related evidence with the opposite negation or polarity.", [best])
    if numeric_conflict:
        return ClaimResult(claim, "uncertain", "The wording is related, but the claim's numerical fact is missing or differs in the cited evidence.", [best])
    if covered == 1.0:
        return ClaimResult(claim, "supported", "All content words and numerical facts in the claim are present in this reference statement, with compatible polarity.", [best])
    return ClaimResult(claim, "uncertain", "The reference supports some wording, but does not establish every part of the claim.", [best])


def check_answer(reference: str, answer: str) -> list[ClaimResult]:
    """Return a verdict, explanation, and evidence for each extracted claim.

    Verdicts are ``supported``, ``unsupported``, or ``uncertain``. This is a
    lexical baseline, not a semantic entailment model.
    """
    sentences = _sentences(reference or "")
    return [_verify(claim, sentences) for claim in extract_claims(answer or "")]
