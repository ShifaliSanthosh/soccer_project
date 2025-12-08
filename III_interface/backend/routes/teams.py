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
    logger.info(f"Get all Teams page={page}, size={page_size}")
    data = db.get_all_teams(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No teams found")
    return data

@router.get("/teams/name/{team_name}")
def get_team_by_name(team_name: str):
    if not team_name.strip():
        raise HTTPException(status_code=400, detail="Team name cannot be empty")
    logger.info(f"Get Team by name='{team_name}'")
    data = db.get_team_by_name(team_name.strip())
    if not data:
        raise HTTPException(status_code=404, detail=f"No team found with name {team_name}")
    return data
