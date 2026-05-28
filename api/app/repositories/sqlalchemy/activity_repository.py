from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.activity import Activity


class SqlAlchemyActivityRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, activity_id: UUID) -> Activity | None:
        return self._session.get(Activity, activity_id)

    def list_by_project(self, project_id: UUID) -> list[Activity]:
        stmt = (
            select(Activity)
            .where(Activity.project_id == project_id)
            .order_by(Activity.created_at.desc())
        )
        return list(self._session.scalars(stmt).all())

    def save(self, activity: Activity) -> Activity:
        self._session.add(activity)
        self._session.flush()
        return activity

    def delete(self, activity_id: UUID) -> None:
        activity = self._session.get(Activity, activity_id)
        if activity is not None:
            self._session.delete(activity)
            self._session.flush()
