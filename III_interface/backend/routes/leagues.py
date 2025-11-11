from fastapi import APIRouter, HTTPException
from typing import List
from ..models import DynamicNode
from ..dependencies import db, get_logger_for

logger = get_logger_for("league_route")
router = APIRouter()

@router.get("/leagues", response_model=List[DynamicNode])
def get_all_leagues(page: int = 1, page_size: int = 10):
    logger.info(f"Fetching leagues page={page}, size={page_size}")
    data = db.get_all_leagues(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No leagues found")
    return data

@router.get("/leagues/{ID}", response_model=List[DynamicNode])
def get_all_leagues(league_id: int):
    logger.info(f"Fetching league by ID: {league_id}")
    data = db.get_league_by_id(league_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"League with ID={league_id} not found")
    return data