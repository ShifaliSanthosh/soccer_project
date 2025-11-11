from fastapi import FastAPI
from .routes.teams import router as teams_router
from .routes.players import router as players_router
from .routes.countries_leagues import router as countries_router
from .routes.matches import router as matches_router
from .routes.summary import router as summary_router
from .routes.countries_leagues import router as countries_leagues_router
from utils.logger import get_logger

logger = get_logger("main_app", log_file="fastapi_app.log", log_dir="logs")

app = FastAPI(title="Neo4j Football API")

# Include routers
app.include_router(summary_router, prefix="/summary", tags=["Summary"])
app.include_router(teams_router, prefix="/teams", tags=["Teams"])
app.include_router(players_router, prefix="/players", tags=["Players"])
app.include_router(countries_router, prefix="/countries", tags=["Countries"])
app.include_router(matches_router, prefix="/matches", tags=["Matches"])
app.include_router(countries_leagues_router, prefix="/countries-leagues", tags=["Countries & Leagues"])  # ✅ NEW

@app.on_event("startup")
async def startup_event():
    logger.info("FastAPI application started.")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("FastAPI application shutting down.")