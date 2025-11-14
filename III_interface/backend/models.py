from pydantic import BaseModel, Field, ConfigDict
from typing import List

class DynamicNode(BaseModel):
    model_config = ConfigDict(extra="allow")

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

class SummaryResponse(BaseModel):
    team_name: str
    team_short_name: str
    matches_played: int
    leagues: List[str]