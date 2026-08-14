from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.job import Job
from app.schemas.job import JobCreate
from app.models.screening_call import ScreeningCall


router = APIRouter(tags=["Jobs"])


@router.post("/jobs")
def create_job(
    job: JobCreate,
    db: Session = Depends(get_db),
):
    db_job = Job(
        title=job.title,
        description=job.description,
        hunar_agent_id=job.hunar_agent_id,
        hunar_agent_name=job.hunar_agent_name,
    )

    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    return db_job


@router.get("/jobs")
def list_jobs(
    db: Session = Depends(get_db),
):
    return db.query(Job).all()


@router.get("/jobs/{job_id}/applications")
def list_job_applications(
    job_id: int,
    db: Session = Depends(get_db),
):
    results = (
        db.query(Application, Candidate)
        .join(
            Candidate,
            Application.candidate_id == Candidate.id,
        )
        .filter(Application.job_id == job_id)
        .all()
    )

    response = []

    for application, candidate in results:
        screening_call = (
            db.query(ScreeningCall)
            .filter(
                ScreeningCall.application_id
                == application.id
            )
            .order_by(ScreeningCall.id.desc())
            .first()
        )

        result = (
            screening_call.result_json
            if screening_call
            else None
        )

        response.append(
            {
                "application_id": application.id,
                "status": application.status,
                "candidate": {
                    "id": candidate.id,
                    "name": candidate.name,
                    "phone_number": candidate.phone_number,
                    "email": candidate.email,
                },
                "screening_summary": {
                    "overall_score": (
                        result.get("overall_score")
                        if result
                        else None
                    ),
                    "recommendation": (
                        result.get("recommendation")
                        if result
                        else None
                    ),
                    "interest_level": (
                        result.get("interest_level")
                        if result
                        else None
                    ),
                },
            }
        )

    return response