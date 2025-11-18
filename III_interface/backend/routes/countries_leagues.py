from fastapi import APIRouter, HTTPException
from typing import List, Dict
from ..dependencies import db, get_logger_for

logger = get_logger_for("country_league_route")
router = APIRouter()

@router.get("/countries-leagues", response_model=List[Dict[str, str]])
def get_countries_with_leagues(force_error: bool = False, force_empty: bool = False):
    if force_error:
        raise HTTPException(status_code=400, detail="Invalid request or data source error")
    if force_empty:
        raise HTTPException(status_code=404, detail="No countries or leagues found.")
    logger.info("Fetching countries with their leagues")
    data = db.get_all_countries_with_leagues()
    if data is None:
        raise HTTPException(status_code=400, detail="Invalid request or data source error")
    if not data:
        raise HTTPException(status_code=404, detail="No countries or leagues found.")
    return data