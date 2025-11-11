from fastapi import APIRouter, HTTPException, Query
from typing import List
from ..models import DynamicNode
from ..dependencies import db, get_logger_for

logger = get_logger_for("matches_route")
router = APIRouter()

@router.get("/matches", response_model=List[DynamicNode])
def get_all_matches(page: int = 1, page_size: int = 10):
    logger.info(f"Fetching Matches page={page}, size={page_size}")
    data = db.get_all_matches(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No Matches found")
    return data

@router.get("/matches/{ID}", response_model=List[DynamicNode])
def get_all_matches(match_id: int):
    logger.info(f"Fetching Match by ID: {match_id}")
    data = db.get_match_by_id(match_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"match with ID={match_id} not found")
    return data