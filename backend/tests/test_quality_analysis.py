"""Unit tests for the deterministic Chinese AI-content anti-slop analyzer."""

import pytest

from app.quality_analysis.analyzer import analyze_quality, QualityReport, _ALL_PATTERNS


class TestAnalyzerInitialization:
    """Test that the analyzer is properly initialized with patterns."""

    def test_all_patterns_defined(self):
        """Verify that _ALL_PATTERNS is non-empty and well-formed."""
        assert len(_ALL_PATTERNS) > 0, "Expected at least one pattern defined"
        for pattern, category, weight in _ALL_PATTERNS:
            assert isinstance(pattern, str), f"Pattern should be str, got {type(pattern)}"
            assert isinstance(category, str), f"Category should be str, got {type(category)}"
            assert 0 <= weight <= 1, f"Weight should be in [0,1], got {weight}"


class TestQualityReportDataclass:
    """Test QualityReport dataclass structure."""

    def test_defaults(self):
        """Test QualityReport with minimal fields."""
        report = QualityReport(text="test", overall_score=0.5, ai_likelihood=0.5)
        assert report.text == "test"
        assert report.overall_score == 0.5
        assert report.ai_likelihood == 0.5
        assert report.detected_patterns == []
        assert report.pattern_categories == []
        assert report.suggestions == []
        assert report.normalized_text == ""

    def test_all_fields(self):
        """Test QualityReport with all fields populated."""
        report = QualityReport(
            text="sample text",
            overall_score=0.75,
            ai_likelihood=0.25,
            detected_patterns=["pattern1", "pattern2"],
            pattern_categories=["calque", "filler"],
            suggestions=["suggestion1", "suggestion2"],
            normalized_text="normalized",
        )
        assert report.text == "sample text"
        assert report.overall_score == 0.75
        assert report.ai_likelihood == 0.25
        assert report.detected_patterns == ["pattern1", "pattern2"]
        assert report.pattern_categories == ["calque", "filler"]
        assert report.suggestions == ["suggestion1", "suggestion2"]
        assert report.normalized_text == "normalized"


class TestAnalyzeQuality:
    """Test the analyze_quality function behavior."""

    def test_ai_filler_patterns(self):
        """Text with known AI filler phrases should have high ai_likelihood."""
        text = (
            "In today's digital age, as an AI language model, "
            "we can see that this is very important."
        )
        report = analyze_quality(text)
        # Filler patterns detected, so ai_likelihood should be > 0
        assert report.ai_likelihood > 0.0, "Expected AI likelihood > 0 for filler patterns"
        # overall_score should be < 1.0 since AI patterns found
        assert report.overall_score < 1.0, "Expected overall_score < 1 for AI-like text"
        assert len(report.detected_patterns) > 0, "Expected at least one detected pattern"
        assert len(report.suggestions) > 0, "Expected at least one suggestion"

    def test_clean_human_text(self):
        """Natural-sounding text should have low ai_likelihood."""
        text = (
            "The project addresses a critical need in climate monitoring, "
            "leveraging edge sensors for real-time data collection."
        )
        report = analyze_quality(text)
        assert report.ai_likelihood == 0.0, "Expected no AI patterns in clean text"
        assert report.overall_score == 1.0, "Expected overall_score = 1.0 for clean human text"
        assert report.detected_patterns == [], "Expected no detected patterns"
        assert "Text appears free" in report.suggestions[0], "Expected generic suggestion for clean text"

    def test_chinese_grammar_markers(self):
        """Chinese text with grammar markers should be detected."""
        text = (
            "首先，我们需要考虑问题的各个方面。其次，这个方案的意义值得考虑。"
        )
        report = analyze_quality(text)
        assert report.ai_likelihood > 0.0, "Expected AI likelihood > 0 for grammar markers"
        assert len(report.detected_patterns) > 0, "Expected at least one grammar marker detected"
        assert len(report.pattern_categories) > 0, "Expected at least one category"
        # Check that Chinese markers were found
        pattern_str = " ".join(report.detected_patterns)
        assert "首先" in pattern_str or "其次" in pattern_str, "Expected Chinese grammar markers"

    def test_empty_text(self):
        """Empty text should produce a valid report (API handles rejection)."""
        report = analyze_quality("")
        assert isinstance(report, QualityReport)
        # Empty text has no patterns, so ai_likelihood = 0, overall_score = 1
        assert report.ai_likelihood == 0.0
        assert report.overall_score == 1.0

    def test_various_calques(self):
        """Calque phrases should be detected."""
        text = "As a result, we need to consider the according to approach."
        report = analyze_quality(text)
        # "according to" and "as a result" are calques
        assert len(report.detected_patterns) >= 2, "Expected at least 2 calque patterns detected"
        categories = report.pattern_categories
        assert "calque" in categories, "Expected 'calque' category in detected patterns"

    def test_detected_patterns_are_subset(self):
        """All detected patterns must come from the defined _ALL_PATTERNS."""
        text = "This is a test sentence with according to and filler."
        report = analyze_quality(text)
        for pattern in report.detected_patterns:
            # Every detected pattern should be in the predefined list
            found = any(p[0] == pattern for p in _ALL_PATTERNS)
            assert found, f"Pattern '{pattern}' not in predefined _ALL_PATTERNS"


class TestOverallScoreInversion:
    """Test that overall_score inverts ai_likelihood as expected."""

    def test_score_inversion(self):
        """high ai_likelihood -> low overall_score and vice versa."""
        # High AI likelihood (filler patterns)
        report_ai = analyze_quality("In today's digital age as an AI language model")
        assert report_ai.ai_likelihood > 0.0, "Expected some AI likelihood for filler text"
        assert report_ai.overall_score < 1.0, "Expected overall_score < 1 for AI-like text"

        # High human likelihood (clean text)
        report_human = analyze_quality("The project addresses a critical need")
        assert report_human.ai_likelihood == 0.0, "Expected no AI patterns in clean text"
        assert report_human.overall_score == 1.0, "Expected overall_score = 1.0 for clean human text"



class TestNormalizeUnicodeWhitespace:
    """Test that _normalize handles Unicode/CJK whitespace correctly."""

    def test_ideographic_space_stripped(self):
        """Ideographic space U+3000 at ends should be stripped."""
        from app.quality_analysis.analyzer import _normalize
        norm = _normalize("　首先其次　")
        assert norm == "首先其次", f"Expected '首先其次', got {repr(norm)}"

    def test_fullwidth_space_stripped(self):
        """Fullwidth space should be stripped from ends like ASCII whitespace."""
        from app.quality_analysis.analyzer import _normalize
        norm = _normalize("  　hello　  ")
        assert norm == "hello", f"Expected 'hello', got {repr(norm)}"

    def test_normal_chinese_unchanged(self):
        """Normal Chinese text without surrounding whitespace should be unchanged."""
        from app.quality_analysis.analyzer import _normalize
        norm = _normalize("正常的文本")
        assert norm == "正常的文本", f"Expected '正常的文本', got {repr(norm)}"


