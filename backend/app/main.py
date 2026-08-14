from fastapi import FastAPI

from app.api.hunar import router as hunar_router
from app.api.jobs import router as jobs_router
from app.api.screenings import router as screenings_router
from app.db.database import Base, engine

# Import models so SQLAlchemy registers them.
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.screening_call import ScreeningCall

from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="AI Hiring Assistant"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://hunar-ai-assignment.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


app.include_router(hunar_router)
app.include_router(jobs_router)
app.include_router(screenings_router)