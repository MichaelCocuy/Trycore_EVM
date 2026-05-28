from uuid import UUID

from sqlalchemy.orm import Session

from app.models.activity import Activity
from app.models.base import new_uuid
from app.repositories.protocols import ActivityRepository, ProjectRepository
from app.schemas.activity import ActivityCreate, ActivityUpdate
from app.services.errors import NotFoundError


class ActivityService:
    def __init__(
        self,
        activity_repo: ActivityRepository,
        project_repo: ProjectRepository,
        session: Session,
    ) -> None:
        self._activity_repo = activity_repo
        self._project_repo = project_repo
        self._session = session

    def create(self, project_id: UUID, payload: ActivityCreate) -> Activity:
        if self._project_repo.get(project_id) is None:
            raise NotFoundError(f"Project {project_id} not found")
        activity = Activity(project_id=project_id, **payload.model_dump())
        if activity.id is None:
            activity.id = new_uuid()
        try:
            saved = self._activity_repo.save(activity)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def update(self, activity_id: UUID, payload: ActivityUpdate) -> Activity:
        activity = self._activity_repo.get(activity_id)
        if activity is None:
            raise NotFoundError(f"Activity {activity_id} not found")
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(activity, field, value)
        try:
            saved = self._activity_repo.save(activity)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
        return saved

    def delete(self, activity_id: UUID) -> None:
        if self._activity_repo.get(activity_id) is None:
            raise NotFoundError(f"Activity {activity_id} not found")
        try:
            self._activity_repo.delete(activity_id)
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise

    def list_by_project(self, project_id: UUID) -> list[Activity]:
        if self._project_repo.get(project_id) is None:
            raise NotFoundError(f"Project {project_id} not found")
        return self._activity_repo.list_by_project(project_id)
