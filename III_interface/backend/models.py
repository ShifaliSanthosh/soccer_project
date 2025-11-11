from pydantic import BaseModel, Field
from typing import List

class DynamicNode(BaseModel):
    class Config:
        extra = "allow"

class LeagueInfo(BaseModel):
    league_id: int
    league_name: str

class CountryWithLeagues(BaseModel):
    country_name: str
    leagues: List[LeagueInfo]

class TeamResponse(BaseModel):
    team: DynamicNode
    team_attributes: List[DynamicNode]

class PlayerResponse(BaseModel):
    player: DynamicNode
    player_attributes: List[DynamicNode]
