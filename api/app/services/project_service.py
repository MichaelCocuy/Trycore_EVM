from uuid import UUID

from sqlalchemy.orm import Session

from app.models.base import new_uuid
from app.models.project import Project
from app.repositories.protocols import ProjectRepository
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.errors import NotFoundError


class ProjectService:
    def __init__(self, repo: ProjectRepository, session: Session) -> None:
        self._repo = repo
        self._session = session

    def create(self, payload: ProjectCreate) -> Project:
        project = Project(name=payload.name, description=payload.description)
        if project.id is None:
            project.id = new_uuid()
        try:
            saved = self._repo.save(project)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def update(self, project_id: UUID, payload: ProjectUpdate) -> Project:
        project = self._repo.get(project_id)
        if project is None:
            raise NotFoundError(f"Project {project_id} not found")
        if payload.name is not None:
            project.name = payload.name
        if payload.description is not None:
            project.description = payload.description
        try:
            saved = self._repo.save(project)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def get(self, project_id: UUID) -> Project:
        project = self._repo.get_with_activities(project_id)
        if project is None:
            raise NotFoundError(f"Project {project_id} not found")
        return project

    def list_all(self) -> list[Project]:
        return self._repo.list_all()

    def delete(self, project_id: UUID) -> None:
        if self._repo.get(project_id) is None:
            raise NotFoundError(f"Project {project_id} not found")
        try:
            self._repo.delete(project_id)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
