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

@router.get("/matches/{match_id}")
def get_match_with_team_names(match_id: int):
    if match_id <= 0:
        raise HTTPException(status_code=400, detail="Invalid match_id")
    logger.info(f"Fetching Match details for ID={match_id}")
    data = db.get_match_with_team_names(match_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"No match found with ID {match_id}")
    return data
