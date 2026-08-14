from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.screening_call import ScreeningCall
from app.schemas.screening import StartScreeningRequest
from app.services.hunar_service import HunarService


router = APIRouter(tags=["Screenings"])

hunar_service = HunarService()


@router.post("/applications/{application_id}/screen")
async def start_screening(
    application_id: int,
    payload: StartScreeningRequest,
    db: Session = Depends(get_db),
):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == application.candidate_id
        )
        .first()
    )

    job = (
        db.query(Job)
        .filter(Job.id == application.job_id)
        .first()
    )

    call = await hunar_service.create_call(
        agent_id=job.hunar_agent_id,
        callee_name=candidate.name,
        mobile_number=candidate.phone_number,
        custom_data=payload.custom_data,
    )

    screening_call = ScreeningCall(
        application_id=application.id,
        hunar_call_id=call["id"],
        request_id=call.get("request_id"),
        status=call["status"],
        lifecycle_status=call.get(
            "lifecycle_status"
        ),
    )

    application.status = "SCREENING_STARTED"

    db.add(screening_call)
    db.commit()
    db.refresh(screening_call)

    return screening_call


@router.post(
    "/screening-calls/{screening_call_id}/sync"
)
async def sync_screening_call(
    screening_call_id: int,
    db: Session = Depends(get_db),
):
    screening_call = (
        db.query(ScreeningCall)
        .filter(
            ScreeningCall.id == screening_call_id
        )
        .first()
    )

    if not screening_call:
        raise HTTPException(
            status_code=404,
            detail="Screening call not found",
        )

    # Completed results are treated as final.
    # This also prevents seeded/mock results from being
    # overwritten by an incomplete Hunar response.
    if (
        screening_call.lifecycle_status == "COMPLETED"
        and screening_call.result_json is not None
    ):
        return screening_call

    hunar_call = await hunar_service.get_call(
        screening_call.hunar_call_id
    )

    screening_call.status = hunar_call.get("status")
    screening_call.lifecycle_status = hunar_call.get(
        "lifecycle_status"
    )

    # Do not replace an existing result with null.
    if hunar_call.get("result") is not None:
        screening_call.result_json = hunar_call.get("result")

    application = (
        db.query(Application)
        .filter(
            Application.id
            == screening_call.application_id
        )
        .first()
    )

    lifecycle_status = hunar_call.get(
        "lifecycle_status"
    )

    if lifecycle_status == "COMPLETED":
        application.status = "SCREENING_COMPLETED"

    elif lifecycle_status == "FAILED":
        application.status = "SCREENING_FAILED"

    elif lifecycle_status == "NOT_CONNECTED":
        application.status = "NOT_CONNECTED"

    db.commit()
    db.refresh(screening_call)

    return screening_call


@router.get(
    "/applications/{application_id}/screening"
)
def get_application_screening(
    application_id: int,
    db: Session = Depends(get_db),
):
    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == application.candidate_id
        )
        .first()
    )

    job = (
        db.query(Job)
        .filter(Job.id == application.job_id)
        .first()
    )

    screening_call = (
        db.query(ScreeningCall)
        .filter(
            ScreeningCall.application_id
            == application.id
        )
        .order_by(ScreeningCall.id.desc())
        .first()
    )

    return {
        "application_id": application.id,
        "application_status": application.status,
        "candidate": {
            "id": candidate.id,
            "name": candidate.name,
            "phone_number": candidate.phone_number,
            "email": candidate.email,
        },
        "job": {
            "id": job.id,
            "title": job.title,
            "hunar_agent_id": job.hunar_agent_id,
            "hunar_agent_name": job.hunar_agent_name,
        },
        "screening_call": {
            "id": screening_call.id,
            "status": screening_call.status,
            "lifecycle_status": (
                screening_call.lifecycle_status
            ),
            "result": screening_call.result_json,
        }
        if screening_call
        else None,
    }