from pydantic import BaseModel, Field
from typing import List

class DynamicNode(BaseModel):
    class Config:
        extra = "allow"

class TeamResponse(BaseModel):
    team: DynamicNode
    team_attributes: List[DynamicNode]

class PlayerResponse(BaseModel):
    player: DynamicNode
    player_attributes: List[DynamicNode]
