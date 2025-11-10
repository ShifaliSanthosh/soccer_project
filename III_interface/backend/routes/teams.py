from fastapi import APIRouter, HTTPException
from ..neo4j_connector import Neo4jConnector
from ..models import Team

router = APIRouter()
db = Neo4jConnector()

@router.get("/teams/{ID}", response_model=Team)
def get_team(ID: int):
    data = db.get_team_by_id(ID)
    if not data:
        raise HTTPException(status_code=404, detail="Team not found")
    return Team(**data[0])