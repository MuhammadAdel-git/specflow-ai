import os
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Field, Session, SQLModel, create_engine, select

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./specflow.db")
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

class SpecCreate(BaseModel):
    title: str
    brief: str

class SpecRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    brief: str
    status: str = "draft_mvp"
    qa_gate_status: str = "planned_a2a"
    spec_json: str

app = FastAPI(title="SpecFlow AI API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

@app.get("/health")
def health():
    return {"status": "ok", "gemini_configured": bool(os.getenv("GEMINI_API_KEY"))}

@app.post("/api/specs", response_model=SpecRecord)
def create_spec(payload: SpecCreate):
    draft = (
        f'{{"title": "{payload.title}", "endpoints": ["POST /api/specs", "GET /api/specs"], '
        f'"acceptance_criteria": ["Validate input brief", "Persist record", "Audit via A2A QA Gate"]}}'
    )
    record = SpecRecord(title=payload.title, brief=payload.brief, spec_json=draft)
    with Session(engine) as session:
        session.add(record)
        session.commit()
        session.refresh(record)
        return record

@app.get("/api/specs", response_model=list[SpecRecord])
def list_specs():
    with Session(engine) as session:
        return list(session.exec(select(SpecRecord).order_by(SpecRecord.id.desc())).all())
