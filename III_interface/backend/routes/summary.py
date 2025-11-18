from fastapi import APIRouter, HTTPException
from typing import List
from ..models import DynamicNode, SummaryResponse
from ..dependencies import db, get_logger_for

logger = get_logger_for("summary_route")
router = APIRouter()

@router.get("/summary", response_model=List[SummaryResponse])
def get_summary(force_error: bool = False, force_empty: bool = False):
    if force_error:
        raise HTTPException(status_code=400, detail="Invalid request or data source error")
    if force_empty:
        raise HTTPException(status_code=404, detail="No data found")
    logger.info("Fetching database summary...")
    data = db.get_summary()
    if data is None:
        raise HTTPException(status_code=400, detail="Invalid request or data source error")
    if not data:
        logger.warning("No data found.")
        raise HTTPException(status_code=404, detail="No data found.")
    return data
