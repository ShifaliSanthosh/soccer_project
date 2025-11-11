from fastapi import APIRouter, HTTPException
from typing import List, Dict
from ..dependencies import db, get_logger_for

logger = get_logger_for("country_league_route")
router = APIRouter()

@router.get("/countries-leagues", response_model=List[Dict[str, str]])
def get_countries_with_leagues():
    logger.info("Fetching countries with their leagues")
    data = db.get_all_countries_with_leagues()
    if not data:
        raise HTTPException(status_code=404, detail="No countries or leagues found.")
    return data