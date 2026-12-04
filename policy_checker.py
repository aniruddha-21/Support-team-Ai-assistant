#!/usr/bin/env python3
"""A small, dependency-free policy-grounding checker.

It deliberately uses transparent lexical rules, not a language model.  Each
answer sentence (or bullet) is treated as a claim and compared with the most
similar policy sentence.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for", "from",
    "in", "is", "it", "of", "on", "or", "the", "their", "to", "within", "with",
    "will", "after", "before", "that", "this", "they", "we", "you", "your",
}
NEGATIONS = {"not", "no", "never", "cannot", "cant", "without", "ineligible"}
NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\b")


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: str | None
    reason: str
    similarity: float


def _sentences(text: str) -> list[str]:
    """Split plain text into useful sentence / bullet-sized claims."""
    cleaned = re.sub(r"[\r\n]+\s*[-*•]?\s*", ". ", text.strip())
    pieces = re.split(r"(?<=[.!?])\s+|;\s*", cleaned)
    return [piece.strip(" .\t") for piece in pieces if piece.strip(" .\t")]


def _words(text: str) -> set[str]:
    # A tiny suffix normalizer makes 'returned' and 'return' comparable.
    words = re.findall(r"[a-z0-9']+", text.lower())
    normalized = set()
    for word in words:
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word.endswith("ed") and len(word) > 4:
            word = word[:-2]
        elif word.endswith("s") and len(word) > 3:
            word = word[:-1]
        if word not in STOP_WORDS:
            normalized.add(word)
    return normalized


def _similarity(left: str, right: str) -> float:
    left_words, right_words = _words(left), _words(right)
    if not left_words or not right_words:
        return 0.0
    # Coverage of the claim is more useful here than ordinary Jaccard: policy
    # sentences often contain constraints a short customer-facing claim omits.
    return len(left_words & right_words) / len(left_words)


def _is_negated(text: str) -> bool:
    words = _words(text)
    return bool(words & NEGATIONS) or "can't" in text.lower()


def _numbers(text: str) -> set[str]:
    return set(NUMBER_RE.findall(text))


def _best_evidence(claim: str, policy_sentences: Iterable[str]) -> tuple[str | None, float]:
    ranked = [(sentence, _similarity(claim, sentence)) for sentence in policy_sentences]
    if not ranked:
        return None, 0.0
    return max(ranked, key=lambda item: item[1])


def check_answer(reference_text: str, answer_text: str) -> list[ClaimVerdict]:
    """Return one transparent verdict per claim in *answer_text*.

    Verdicts are SUPPORTED, CONTRADICTED, UNSUPPORTED, or OFF_TOPIC.  A
    contradiction is reserved for a clear number or polarity conflict with a
    related policy sentence; otherwise the checker is conservative and calls
    the claim unsupported.
    """
    policy_sentences = _sentences(reference_text)
    results: list[ClaimVerdict] = []

    for claim in _sentences(answer_text):
        evidence, score = _best_evidence(claim, policy_sentences)
        claim_numbers = _numbers(claim)
        evidence_numbers = _numbers(evidence or "")
        related = score >= 0.34
        opposite_polarity = evidence is not None and _is_negated(claim) != _is_negated(evidence)
        number_conflict = bool(claim_numbers and evidence_numbers and claim_numbers != evidence_numbers)

        if score >= 0.67 and not number_conflict and not opposite_polarity:
            verdict, reason = "SUPPORTED", "The claim's key terms match this policy sentence."
        elif related and (number_conflict or opposite_polarity):
            detail = "number" if number_conflict else "permission/negation"
            verdict, reason = "CONTRADICTED", f"A related policy sentence conflicts on {detail}."
        elif related:
            verdict, reason = "UNSUPPORTED", "The claim is related to the policy, but its key detail is not stated."
        else:
            verdict, reason = "OFF_TOPIC", "No policy sentence shares enough meaningful terms with this claim."

        results.append(ClaimVerdict(claim, verdict, evidence, reason, round(score, 2)))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer claims against a policy document.")
    parser.add_argument("--reference", required=True, type=Path, help="Path to the policy text file")
    parser.add_argument("--answer", required=True, type=Path, help="Path to the answer text file")
    parser.add_argument("--pretty", action="store_true", help="Indent JSON output")
    args = parser.parse_args()

    verdicts = check_answer(args.reference.read_text(encoding="utf-8"), args.answer.read_text(encoding="utf-8"))
    print(json.dumps([asdict(verdict) for verdict in verdicts], indent=2 if args.pretty else None))


if __name__ == "__main__":
    main()
