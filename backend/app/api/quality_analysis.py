"""FastAPI routes for Chinese AI-content quality analysis."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.quality_analysis.analyzer import analyze_quality, QualityReport

router = APIRouter(tags=["quality-analysis"])


class AnalyzeRequest(BaseModel):
    """Request body for quality analysis."""
    text: str = Field(..., description="Chinese or multiline text to analyze")


class AnalyzeResponse(BaseModel):
    """Response body returning structured quality report."""
    overall_score: float
    ai_likelihood: float
    detected_patterns: list[str]
    pattern_categories: list[str]
    suggestions: list[str]
    normalized_text: str


@router.post("/quality-analysis", response_model=AnalyzeResponse)
async def quality_analysis_endpoint(req: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze text for AI-generated Chinese patterns.

    Deterministic offline analyzer; returns a structured quality report
    with an overall human-likeness score, detected AI-slop patterns,
    and concrete suggestions.
    """
    if not req.text or not req.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Input text must not be empty.",
        )

    report: QualityReport = analyze_quality(req.text)

    return AnalyzeResponse(
        overall_score=report.overall_score,
        ai_likelihood=report.ai_likelihood,
        detected_patterns=report.detected_patterns,
        pattern_categories=report.pattern_categories,
        suggestions=report.suggestions,
        normalized_text=report.normalized_text,
    )
