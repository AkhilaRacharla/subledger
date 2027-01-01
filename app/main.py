"""Starts the application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registers all the tables on Base)
from app.db import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Creates missing tables on startup. It does not alter existing ones.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="SubLedger", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}
