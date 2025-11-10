from fastapi import FastAPI
from .routes.leagues import router as leagues_router
from .routes.teams import router as teams_router
from utils.logger import get_logger

logger = get_logger("fastapi_app", log_file="fastapi_app.log", log_dir="logs")

app = FastAPI(title="Neo4j API")

app.include_router(leagues_router)
app.include_router(teams_router)

@app.on_event("startup")
async def startup_event():
    logger.info("FastAPI application started.")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("FastAPI application shutting down.")