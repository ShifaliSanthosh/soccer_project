from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from .neo4j_connector import Neo4jConnector
from .routes.teams import router as teams_router
from .routes.players import router as players_router
from .routes.matches import router as matches_router
from .routes.summary import router as summary_router
from .routes.countries_leagues import router as countries_leagues_router
from utils.logger import get_logger

logger = get_logger("main_app", log_file="fastapi_app.log", log_dir="logs")

@asynccontextmanager
async def lifespan(app: FastAPI):
    db = Neo4jConnector()
    yield
    db.close()

app = FastAPI(lifespan=lifespan, title="Neo4j Football API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(summary_router, tags=["Summary"])
app.include_router(teams_router, tags=["Teams"])
app.include_router(players_router, tags=["Players"])
app.include_router(matches_router, tags=["Matches"])
app.include_router(countries_leagues_router, tags=["Countries & Leagues"])
