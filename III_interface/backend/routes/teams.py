from fastapi import APIRouter, HTTPException
from typing import List
from ..models import DynamicNode, TeamResponse
from ..dependencies import db, get_logger_for

logger = get_logger_for("teams_route")
router = APIRouter()

@router.get("/teams", response_model=List[DynamicNode])
def get_all_teams(page: int = 1, page_size: int = 10):
    if page < 1 or page_size < 1 or page_size > 10:
        raise HTTPException(status_code=400, detail="Invalid pagination parameters")
    logger.info(f"Get all Teams page ={page}")
    data = db.get_all_teams(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No teams found")
    return data

@router.get("/teams/{team_api_id}", response_model=TeamResponse)
def get_team_by_id(team_api_id: int):
    if team_api_id <= 0:
        raise HTTPException(status_code=400, detail="Invalid team_api_id")
    logger.info(f"Get Team {team_api_id}")
    data = db.get_team_by_id(team_api_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"No team found with API ID {team_api_id}")
    return data
