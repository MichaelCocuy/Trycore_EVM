from uuid import UUID

from app.models.activity import Activity
from app.models.project import Project


class InMemoryProjectRepository:
    def __init__(self) -> None:
        self._items: dict[UUID, Project] = {}

    def get(self, project_id):
        return self._items.get(project_id)

    def get_with_activities(self, project_id):
        return self._items.get(project_id)

    def list_all(self):
        return list(self._items.values())

    def save(self, project):
        self._items[project.id] = project
        return project

    def delete(self, project_id):
        self._items.pop(project_id, None)


class InMemoryActivityRepository:
    def __init__(self) -> None:
        self._items: dict[UUID, Activity] = {}

    def get(self, activity_id):
        return self._items.get(activity_id)

    def list_by_project(self, project_id):
        return [a for a in self._items.values() if a.project_id == project_id]

    def save(self, activity):
        self._items[activity.id] = activity
        return activity

    def delete(self, activity_id):
        self._items.pop(activity_id, None)


class FakeSession:
    """Stand-in for SQLAlchemy Session — only the methods services call."""

    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True
