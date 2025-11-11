from fastapi import APIRouter, HTTPException
from typing import List
from ..models import DynamicNode
from ..dependencies import db, get_logger_for

logger = get_logger_for("country_route")
router = APIRouter()

@router.get("/countries", response_model=List[DynamicNode])
def get_all_countries(page: int = 1, page_size: int = 10):
    logger.info(f"Fetching countries page={page}, size={page_size}")
    data = db.get_all_countries(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No countries found.")
    return data
