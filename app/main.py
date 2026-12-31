from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai import ask_ollama
from app.config import settings
from app.database import create_tables, get_db
from app.models import AIHistory, Record
from app.schemas import AskRequest, AskResponse, RecordCreate, RecordRead


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="Local AI CRUD API", version="1.0.0", lifespan=lifespan)


@app.get("/records", response_model=list[RecordRead])
def list_records(db: Session = Depends(get_db)) -> list[Record]:
    return list(db.scalars(select(Record).order_by(Record.id)).all())


@app.get("/records/{record_id}", response_model=RecordRead)
def get_record(record_id: int, db: Session = Depends(get_db)) -> Record:
    record = db.get(Record, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
    return record


@app.post("/records", response_model=RecordRead, status_code=status.HTTP_201_CREATED)
def create_record(payload: RecordCreate, db: Session = Depends(get_db)) -> Record:
    record = Record(title=payload.title, content=payload.content)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.put("/records/{record_id}", response_model=RecordRead)
def replace_record(
    record_id: int, payload: RecordCreate, db: Session = Depends(get_db)
) -> Record:
    record = db.get(Record, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
    record.title = payload.title
    record.content = payload.content
    db.commit()
    db.refresh(record)
    return record


@app.delete("/records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(record_id: int, db: Session = Depends(get_db)) -> Response:
    record = db.get(Record, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
    db.delete(record)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/ai/ask", response_model=AskResponse)
async def ask_ai(payload: AskRequest, db: Session = Depends(get_db)) -> AIHistory:
    answer = await ask_ollama(payload.question)
    history = AIHistory(
        question=payload.question,
        answer=answer,
        model=settings.model_name,
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history
