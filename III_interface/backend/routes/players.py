from fastapi import APIRouter, HTTPException
from typing import List
from ..models import DynamicNode, PlayerResponse
from ..dependencies import db, get_logger_for

logger = get_logger_for("players_route")
router = APIRouter()


@router.get("/players", response_model=List[DynamicNode])
def get_all_players(page: int = 1, page_size: int = 10):
    logger.info(f"Get all Players page ={page}")
    data = db.get_all_players(page, page_size)
    if not data:
        raise HTTPException(status_code=404, detail="No players found")
    return data

@router.get("/players/{Name}", response_model=PlayerResponse)
def get_player_by_name(player_name: str):
    logger.info(f"Get Player {player_name}")
    data = db.get_player_by_name(player_name)
    if not data:
        raise HTTPException(status_code=404, detail=f"No player found with Name {player_name}")
    return data
