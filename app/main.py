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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/notes", response_model=list[RecordRead])
@app.get("/records", response_model=list[RecordRead])
def list_records(db: Session = Depends(get_db)) -> list[Record]:
    return list(db.scalars(select(Record).order_by(Record.id)).all())


@app.get("/notes/{record_id}", response_model=RecordRead)
@app.get("/records/{record_id}", response_model=RecordRead)
def get_record(record_id: int, db: Session = Depends(get_db)) -> Record:
    record = db.get(Record, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
    return record


@app.post("/notes", response_model=RecordRead, status_code=status.HTTP_201_CREATED)
@app.post("/records", response_model=RecordRead, status_code=status.HTTP_201_CREATED)
def create_record(payload: RecordCreate, db: Session = Depends(get_db)) -> Record:
    record = Record(title=payload.title, content=payload.content)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.put("/notes/{record_id}", response_model=RecordRead)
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


@app.delete("/notes/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
@app.delete("/records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(record_id: int, db: Session = Depends(get_db)) -> Response:
    record = db.get(Record, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
    db.delete(record)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/ai/history", response_model=list[AskResponse])
def list_ai_history(db: Session = Depends(get_db)) -> list[AIHistory]:
    return list(db.scalars(select(AIHistory).order_by(AIHistory.id)).all())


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
