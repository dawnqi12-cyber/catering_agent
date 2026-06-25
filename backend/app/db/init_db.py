from backend.app import models  # noqa: F401 - register SQLAlchemy models
from backend.app.core.database import Base, SessionLocal, engine
from backend.app.db.mock_data import seed_mock_data


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_mock_data(db)


if __name__ == "__main__":
    init_db()
    print("Database initialized with mock catering data.")
