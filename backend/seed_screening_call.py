# DUE TO THE GUARDRAILS, I AM NOT ABLE TO MAKE A CALL AT THE MOMENT,
# SO THE SCREENING_STATUS WON'T UPDATE AND I WON'T HAVE A CALL RESULT => SO I AM USING A SEEDED SCREENING CALL TO DEMONSTRATE THE WORKFLOW

from app.db.database import SessionLocal
from app.models.application import Application
from app.models.screening_call import ScreeningCall
from app.models.candidate import Candidate
from app.models.job import Job


APPLICATION_ID = 1


def seed_screening_result():
    db = SessionLocal()

    try:
        application = (
            db.query(Application)
            .filter(Application.id == APPLICATION_ID)
            .first()
        )

        if not application:
            print("Application not found.")
            return

        screening_call = (
            db.query(ScreeningCall)
            .filter(ScreeningCall.application_id == APPLICATION_ID)
            .order_by(ScreeningCall.id.desc())
            .first()
        )

        if not screening_call:
            print("No screening call found for this application.")
            return

        screening_call.status = "COMPLETED"
        screening_call.lifecycle_status = "COMPLETED"

        screening_call.result_json = {
            "concerns": [
                "Limited experience with large-scale distributed systems"
            ],
            "strengths": [
                "Strong Python fundamentals",
                "Good backend API experience"
            ],
            "next_steps": "Proceed to technical interview",
            "call_outcome": "Completed",
            "notice_period": "30 days",
            "overall_score": 82,
            "interest_level": "High",
            "recommendation": "Proceed",
            "role_fit_score": 84,
            "technical_score": 80,
            "experience_score": 78,
            "candidate_summary": (
                "Candidate has relevant backend development experience "
                "and appears suitable for the next round."
            ),
            "communication_score": 85,
            "years_of_experience": 3,
            "key_skills_mentioned": [
                "Python",
                "FastAPI",
                "PostgreSQL",
                "REST APIs"
            ]
        }

        application.status = "SCREENING_COMPLETED"

        db.commit()

        print("Mock screening result added to existing screening call.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_screening_result()