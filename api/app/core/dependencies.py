from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.repositories.sqlalchemy.activity_repository import SqlAlchemyActivityRepository
from app.repositories.sqlalchemy.project_repository import SqlAlchemyProjectRepository
from app.services.activity_service import ActivityService
from app.services.project_service import ProjectService


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_project_service(session: Session = Depends(get_db)) -> ProjectService:
    return ProjectService(repo=SqlAlchemyProjectRepository(session), session=session)


def get_activity_service(session: Session = Depends(get_db)) -> ActivityService:
    return ActivityService(
        activity_repo=SqlAlchemyActivityRepository(session),
        project_repo=SqlAlchemyProjectRepository(session),
        session=session,
    )
