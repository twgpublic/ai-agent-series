import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.agent import run_agent
from app.db import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(name)s - %(message)s")
    Base.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)


class ChatIn(BaseModel):
    session_id: str
    message: str


@app.post("/chat")
def chat(body: ChatIn, db: Session = Depends(get_db)):
    return {"reply": run_agent(db, body.session_id, body.message)}