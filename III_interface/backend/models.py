from pydantic import BaseModel, Field
from typing import Optional

class League(BaseModel):
    ID: int
    Country_ID: Optional[str] = Field(alias="Country ID")
    Name: Optional[str] = Field(alias="Name")

    class Config:
        allow_population_by_field_name = True

class Team(BaseModel):
    ID: Optional[int]
    Team_API_ID: Optional[int] = Field(alias="Team API ID")
    Team_FIFA_API_ID: Optional[float] = Field(alias="Team FIFA API ID")
    Team_Long_Name: Optional[str] = Field(alias="Team Long Name")
    Team_Short_Name: Optional[str] = Field(alias="Team Short Name")
    Team_Name: Optional[str] = Field(alias="Team Name")

    class Config:
        allow_population_by_field_name = True