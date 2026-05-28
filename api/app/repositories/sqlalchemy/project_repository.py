from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.project import Project


class SqlAlchemyProjectRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, project_id: UUID) -> Project | None:
        return self._session.get(Project, project_id)

    def get_with_activities(self, project_id: UUID) -> Project | None:
        stmt = (
            select(Project)
            .options(selectinload(Project.activities))
            .where(Project.id == project_id)
        )
        return self._session.scalar(stmt)

    def list_all(self) -> list[Project]:
        return list(
            self._session.scalars(select(Project).order_by(Project.created_at.desc())).all()
        )

    def save(self, project: Project) -> Project:
        self._session.add(project)
        self._session.flush()
        return project

    def delete(self, project_id: UUID) -> None:
        project = self._session.get(Project, project_id)
        if project is not None:
            self._session.delete(project)
            self._session.flush()
