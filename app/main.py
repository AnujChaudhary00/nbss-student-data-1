import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import briefings, export, review, sources
from app.database import create_db_and_tables
from app.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level="INFO")

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    start_scheduler()
    yield
    stop_scheduler()

app = FastAPI(title="NewsBrief AI", version="0.1.0", lifespan=lifespan)

app.include_router(sources.router)
app.include_router(briefings.router)
app.include_router(review.router)
app.include_router(export.router)

@app.get("/")
def root():
    return {"service": "NewsBrief AI", "status": "running"}
