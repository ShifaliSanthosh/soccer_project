from fastapi import APIRouter, HTTPException
from typing import List
from ..models import DynamicNode, PlayerResponse
from ..dependencies import db, get_logger_for

logger = get_logger_for("players_route")
router = APIRouter()


@router.get("/players", response_model=List[DynamicNode])
def get_all_players(page: int = 1, page_size: int = 10):
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=400, detail="Invalid pagination parameters")
    logger.info(f"Get all Players page ={page}")
    data = db.get_all_players(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No players found")
    return data

@router.get("/players/{player_name}", response_model=PlayerResponse)
def get_player_by_name(player_name: str):
    if not player_name.strip():
        raise HTTPException(status_code=400, detail="Player name cannot be empty")
    logger.info(f"Get Player {player_name}")
    data = db.get_player_by_name(player_name)
    if not data:
        raise HTTPException(status_code=404, detail=f"No player found with Name {player_name}")
    return data
