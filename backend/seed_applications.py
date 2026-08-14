import random

from app.db.database import SessionLocal
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.job import Job


JOB_ID = 1
APPLICATION_COUNT = 25


def seed_applications():
    db = SessionLocal()

    try:
        candidates = db.query(Candidate).all()

        selected_candidates = random.sample(
            candidates,
            min(APPLICATION_COUNT, len(candidates))
        )

        for candidate in selected_candidates:
            existing = (
                db.query(Application)
                .filter(
                    Application.job_id == JOB_ID,
                    Application.candidate_id == candidate.id,
                )
                .first()
            )

            if existing:
                continue

            application = Application(
                job_id=JOB_ID,
                candidate_id=candidate.id,
                status="NOT_STARTED",
            )

            db.add(application)

        db.commit()
        print("Applications seeded successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_applications()