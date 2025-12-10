from fastapi import APIRouter, HTTPException, Query
from typing import List
from ..models import DynamicNode
from ..dependencies import db, get_logger_for

logger = get_logger_for("matches_route")
router = APIRouter()

@router.get("/matches", response_model=List[DynamicNode])
def get_all_matches(page: int = 1, page_size: int = 10):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=400, detail="Invalid pagination parameters")
    logger.info(f"Fetching Matches page={page}, size={page_size}")
    data = db.get_all_matches(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No Matches found")
    return data


@router.get("/matches/search", tags=["Matches"])
def search_match_by_teams(
    home_team: str = Query(..., min_length=1, description="Home team short name "),
    away_team: str = Query(..., min_length=1, description="Away team short name ")
):
    ht = home_team.strip()
    at = away_team.strip()
    if not ht or not at:
        raise HTTPException(status_code=400, detail="Both team names are required")

    logger.info(f"Searching match by short names: home='{ht}' vs away='{at}'")
    data = db.get_match_by_teams_with_details(ht, at)

    return data
