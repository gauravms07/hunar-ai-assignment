from faker import Faker

from app.db.database import SessionLocal
from app.models.candidate import Candidate


fake = Faker("en_IN")


def seed_candidates(count: int = 80):
    db = SessionLocal()

    try:
        existing_count = db.query(Candidate).count()

        if existing_count > 0:
            print(
                f"Candidates already exist ({existing_count}). "
                "Skipping seed."
            )
            return

        candidates = []

        for _ in range(count):
            candidate = Candidate(
                name=fake.name(),
                phone_number=f"+91{fake.msisdn()[-10:]}",
                email=fake.email(),
            )

            candidates.append(candidate)

        db.add_all(candidates)
        db.commit()

        print(f"Seeded {count} candidates.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_candidates()