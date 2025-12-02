"""
API endpoints for Pinterest dataset-based recommendations and search.
"""
from fastapi import APIRouter, Query
from typing import List, Optional
from app.services.recommendations import search_by_style, get_recommendations_by_style, get_trending_styles, get_random_inspirations

router = APIRouter()

@router.get("/search")
def search_decor(
    style: str = Query(..., description="Style keyword to search for"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results")
):
    """Search Pinterest dataset by style keyword."""
    results = search_by_style(style, limit=limit)
    return {"style": style, "results": results, "count": len(results)}

@router.get("/recommendations")
def get_recommendations(
    style: str = Query(..., description="Style for recommendations"),
    limit: int = Query(5, ge=1, le=20)
):
    """Get style-based recommendations."""
    results = get_recommendations_by_style(style, limit=limit)
    return {"style": style, "recommendations": results}

@router.get("/trending")
def get_trending_styles(
    limit: int = Query(10, ge=1, le=50)
):
    """Get trending styles from dataset."""
    styles = get_trending_styles(limit=limit)
    return {"trending_styles": styles}

@router.get("/inspirations")
def get_inspirations(
    limit: int = Query(5, ge=1, le=20)
):
    """Get random inspiration images."""
    inspirations = get_random_inspirations(limit=limit)
    return {"inspirations": inspirations}
