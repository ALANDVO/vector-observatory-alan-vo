"""Deterministic Chinese AI content anti-slop analyzer.

Exports:
    QualityReport - structured result
    analyze_quality - entry point returning QualityReport
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple, Set

# ---------------------------------------------------------------------------
# Deterministic Chinese AI-slop patterns (calques, formulaic phrases, filler).
# Each entry is a (pattern, category, weight) tuple where weight in [0,1]
# indicates likelihood the snippet is AI-generated.  All matching is
# case-insensitive and scans for substring presence.
# ---------------------------------------------------------------------------

# Calque / translationese patterns (common in MT from English/other languages)
_CALQUES: Set[str] = {
    "according to",  # "按照…来" calque
    "in terms of",   # "就…而言"
    "as a result",   # "作为结果"
    "on the other hand",  # "另一方面"
    "in conclusion", # "总之"
    "it is important to note",  # "值得注意"
    "needless to say",  # "不必说"
    "as can be seen",   # "可见"
    "it goes without saying",  # "不言而喻"
    "despite the fact that",  # "尽管"
}

# Formulaic AI filler phrases (common in LLM output)
_FILLERS: Set[str] = {
    "in today's digital age",
    "as an AI language model",
    "as an artificial intelligence",
    "it is worth noting that",
    "it should be noted that",
    "it is important to mention",
    "it is interesting to note",
    "over the years",
    "in recent years",
    "with the advancement of",
    "has become increasingly",
    "plays a crucial role",
    "is essential for",
    "cannot be underestimated",
    "is of great importance",
    "is a key factor",
    "there are many reasons",
    "one of the most important",
    "it is crucial to understand",
    "as we can see",
    "as shown in",
    "as demonstrated by",
    "it goes without saying that",
    "it is clear that",
    "it is obvious that",
    "needless to say",
    "it is vital to",
    "it is necessary to",
    "as a whole",
    "overall",
    "in summary",
    "to conclude",
    "finally",
    "last but not least",
    "in addition",
    "moreover",
    "furthermore",
    "another important aspect",
    "another key point",
    "the first reason is",
    "the second reason is",
    "the third reason is",
    "firstly",
    "secondly",
    "thirdly",
    "lastly",
}

# Grammar / phrasing markers typical of non-native/LLM Chinese output
_GRAMMAR_MARKERS: Set[str] = {
    "正因如此",  # "Therefore / For this reason"
    "可以看到",   # "Can be seen"
    "值得一提的是",  # "Worth mentioning"
    "值得注意的是",  # "It is worth noting"
    "可以看出",   # "Can be seen / Obviously"
    "总的来说",   # "In general / Overall"
    "总之",       # "In short / Basically"
    "首先",       # "Firstly"
    "其次",       # "Secondly"
    "最后",       # "Finally"
    "需要注意的是",  # "It is worth noting"
    "必须要",     # "Must" (redundant modal)
    "由于所以",   # "Because / So" (redundant causality)
    "作为",       # "As" (overused linker)
    "方面",       # "Aspect" (overused counter)
    "问题",       # "Problem" (generic)
    "意义",       # "Meaning / Significance" (generic)
    "价值",       # "Value" (generic)
    "作用",       # "Function / Role" (generic)
    "作用",       # "Effect" (generic)
}

# Combined pattern list for scoring
_ALL_PATTERNS: List[Tuple[str, str, float]] = []

# Populate calques (higher weight)
for p in _CALQUES:
    _ALL_PATTERNS.append((p, "calque", 0.6))

# Populate fillers (medium weight)
for p in _FILLERS:
    _ALL_PATTERNS.append((p, "filler", 0.4))

# Populate grammar markers (medium weight)
for p in _GRAMMAR_MARKERS:
    _ALL_PATTERNS.append((p, "grammar_marker", 0.3))


@dataclass(slots=True)
class QualityReport:
    """Structured quality report for Chinese text analysis."""

    text: str  # original input text
    overall_score: float  # 0.0 = very likely AI, 1.0 = very likely human
    ai_likelihood: float  # derived score 0-1 (higher = more likely AI)
    detected_patterns: List[str] = field(default_factory=list)  # patterns that matched
    pattern_categories: List[str] = field(default_factory=list)  # categories of matched patterns
    suggestions: List[str] = field(default_factory=list)  # actionable suggestions
    normalized_text: str = ""  # stripped/lowercased copy for display


def _normalize(t: str) -> str:
    """Lowercase and strip ASCII and CJK whitespace for pattern matching."""
    import unicodedata
    # Remove leading/trailing ASCII whitespace
    stripped = t.strip()
    # Also strip common CJK/Unicode whitespace (category Zs)
    # Strip from both ends while characters are whitespace
    i = 0
    while i < len(stripped) and unicodedata.category(stripped[i]) == 'Zs':
        i += 1
    j = len(stripped)
    while j > i and unicodedata.category(stripped[j-1]) == 'Zs':
        j -= 1
    stripped = stripped[i:j]
    return stripped.lower()


def _pattern_match(norm: str, pattern: str) -> bool:
    """True if pattern appears as substring in norm text."""
    return pattern.lower() in norm


def _compute_ai_likelihood(matches: List[Tuple[str, str, float]]) -> float:
    """Compute a 0-1 likelihood score from matched pattern weights.

    Heuristic: each match contributes its weight; sum is normalized by the
    maximum possible weight (sum of all pattern weights).  Result clamped [0,1].
    """
    if not _ALL_PATTERNS:
        return 0.0
    total_weight = sum(w for _, _, w in _ALL_PATTERNS)
    if total_weight == 0:
        return 0.0
    matched_weight = sum(w for _, _, w in matches)
    return round(min(matched_weight / total_weight, 1.0), 3)


def _generate_suggestions(
    categories: List[str],
    num_match_categories: int,
) -> List[str]:
    """Return concrete writing suggestions based on detected category mix."""
    suggestions: List[str] = []
    if "calque" in categories:
        suggestions.append(
            "Rewrite calque phrases in natural Chinese; avoid direct English-to-"
            "Chinese literal translation."
        )
    if "filler" in categories:
        suggestions.append(
            "Remove formulaic filler phrases; replace with specific, context-"
            "dependent wording."
        )
    if "grammar_marker" in categories:
        suggestions.append(
            "Replace generic grammar markers with precise connective phrasing "
            "or remove them entirely."
        )
    if num_match_categories == 0 and len(suggestions) == 0:
        suggestions.append(
            "Text appears free of common AI-pattern markers; maintain original "
            "voice and specificity."
        )
    return suggestions


def analyze_quality(text: str) -> QualityReport:
    """Deterministically analyze *text* for AI-generated Chinese patterns.

    Returns a :class:`QualityReport` with:
      - overall_score: 0.0 (very likely human) to 1.0 (very likely AI)
      - ai_likelihood: derived probability-like score
      - detected_patterns: list of matched pattern strings
      - pattern_categories: corresponding category labels
      - suggestions: concrete rewriting hints
      - normalized_text: convenient display copy

    The analyzer is *deterministic*: same input always yields same output; no
    LLM, stochastic model, or external service is invoked.
    """
    norm = _normalize(text)
    matches: List[Tuple[str, str, float]] = []

    for pattern, category, weight in _ALL_PATTERNS:
        if _pattern_match(norm, pattern):
            matches.append((pattern, category, weight))

    ai_likelihood = _compute_ai_likelihood(matches)

    # overall_score inverts ai_likelihood: high ai_likelihood -> low overall_score
    overall_score = round(1.0 - ai_likelihood, 3)

    detected = [m[0] for m in matches]
    categories = [m[1] for m in matches]

    suggestions = _generate_suggestions(categories, len(set(categories)))

    return QualityReport(
        text=text,
        overall_score=overall_score,
        ai_likelihood=ai_likelihood,
        detected_patterns=detected,
        pattern_categories=categories,
        suggestions=suggestions,
        normalized_text=norm,
    )

