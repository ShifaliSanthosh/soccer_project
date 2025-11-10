from fastapi import APIRouter, HTTPException
from ..neo4j_connector import Neo4jConnector
from ..models import League

router = APIRouter()
db = Neo4jConnector()

@router.get("/leagues/{ID}", response_model=League)
def get_league(ID: int):
    data = db.get_league_by_id(ID)
    if not data:
        raise HTTPException(status_code=404, detail="League not found")
    return League(**data[0])