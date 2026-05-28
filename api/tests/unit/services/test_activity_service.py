from decimal import Decimal
from uuid import uuid4

import pytest

from app.models.activity import Activity
from app.models.project import Project
from app.schemas.activity import ActivityCreate, ActivityUpdate
from app.services.activity_service import ActivityService
from app.services.errors import NotFoundError
from tests.unit.services.fakes import (
    FakeSession,
    InMemoryActivityRepository,
    InMemoryProjectRepository,
)


def _seed_project(project_repo: InMemoryProjectRepository) -> Project:
    project = Project(name="P", description=None)
    project.id = uuid4()
    project_repo.save(project)
    return project


def _seed_activity(
    activity_repo: InMemoryActivityRepository, project_id, **overrides
) -> Activity:
    activity = Activity(
        project_id=project_id,
        name=overrides.get("name", "A"),
        bac=overrides.get("bac", Decimal("100")),
        planned_percent=overrides.get("planned_percent", Decimal("0.5")),
        actual_percent=overrides.get("actual_percent", Decimal("0.5")),
        actual_cost=overrides.get("actual_cost", Decimal("50")),
    )
    activity.id = overrides.get("id", uuid4())
    activity_repo.save(activity)
    return activity


def _payload(**overrides) -> ActivityCreate:
    base = dict(
        name="A1",
        bac=Decimal("1000"),
        planned_percent=Decimal("0.5"),
        actual_percent=Decimal("0.4"),
        actual_cost=Decimal("500"),
    )
    base.update(overrides)
    return ActivityCreate(**base)


def test_create_activity_for_existing_project_commits():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    activity_repo = InMemoryActivityRepository()
    project = _seed_project(project_repo)
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    activity = service.create(project_id=project.id, payload=_payload())

    assert activity.project_id == project.id
    assert session.committed is True


def test_create_activity_for_missing_project_raises():
    session = FakeSession()
    service = ActivityService(
        activity_repo=InMemoryActivityRepository(),
        project_repo=InMemoryProjectRepository(),
        session=session,
    )
    with pytest.raises(NotFoundError):
        service.create(
            project_id=uuid4(),
            payload=ActivityCreate(
                name="A",
                bac=Decimal("1"),
                planned_percent=Decimal("0"),
                actual_percent=Decimal("0"),
                actual_cost=Decimal("0"),
            ),
        )


def test_update_activity_changes_fields_and_commits():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    activity_repo = InMemoryActivityRepository()
    project = _seed_project(project_repo)
    activity = _seed_activity(activity_repo, project.id, name="Old")
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    updated = service.update(
        activity.id,
        ActivityUpdate(name="New", actual_cost=Decimal("80")),
    )

    assert updated.name == "New"
    assert updated.actual_cost == Decimal("80")
    assert session.committed is True


def test_update_unknown_activity_raises_not_found():
    session = FakeSession()
    service = ActivityService(
        activity_repo=InMemoryActivityRepository(),
        project_repo=InMemoryProjectRepository(),
        session=session,
    )

    with pytest.raises(NotFoundError):
        service.update(uuid4(), ActivityUpdate(name="X"))


def test_delete_activity_removes_it_and_commits():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    activity_repo = InMemoryActivityRepository()
    project = _seed_project(project_repo)
    activity = _seed_activity(activity_repo, project.id)
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    service.delete(activity.id)

    assert activity_repo.get(activity.id) is None
    assert session.committed is True


def test_delete_unknown_activity_raises_not_found():
    session = FakeSession()
    service = ActivityService(
        activity_repo=InMemoryActivityRepository(),
        project_repo=InMemoryProjectRepository(),
        session=session,
    )

    with pytest.raises(NotFoundError):
        service.delete(uuid4())


def test_list_by_project_returns_only_matching_activities():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    activity_repo = InMemoryActivityRepository()
    project = _seed_project(project_repo)
    other_project = _seed_project(project_repo)
    a = _seed_activity(activity_repo, project.id, name="Mine")
    _seed_activity(activity_repo, other_project.id, name="Other")
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    items = service.list_by_project(project.id)

    assert [act.id for act in items] == [a.id]


def test_list_by_project_for_missing_project_raises():
    session = FakeSession()
    service = ActivityService(
        activity_repo=InMemoryActivityRepository(),
        project_repo=InMemoryProjectRepository(),
        session=session,
    )

    with pytest.raises(NotFoundError):
        service.list_by_project(uuid4())


class _ExplodingActivityRepo(InMemoryActivityRepository):
    def __init__(self, *, fail_on_save: bool = False, fail_on_delete: bool = False):
        super().__init__()
        self._fail_on_save = fail_on_save
        self._fail_on_delete = fail_on_delete

    def save(self, activity):
        if self._fail_on_save:
            raise RuntimeError("boom-save")
        return super().save(activity)

    def delete(self, activity_id):
        if self._fail_on_delete:
            raise RuntimeError("boom-delete")
        return super().delete(activity_id)


def test_create_rolls_back_when_repo_save_raises():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    project = _seed_project(project_repo)
    activity_repo = _ExplodingActivityRepo(fail_on_save=True)
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    with pytest.raises(RuntimeError):
        service.create(project_id=project.id, payload=_payload())

    assert session.committed is False
    assert session.rolled_back is True


def test_update_rolls_back_when_repo_save_raises():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    project = _seed_project(project_repo)
    activity_repo = _ExplodingActivityRepo()
    activity = _seed_activity(activity_repo, project.id)
    activity_repo._fail_on_save = True
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    with pytest.raises(RuntimeError):
        service.update(activity.id, ActivityUpdate(name="Z"))

    assert session.rolled_back is True


def test_delete_rolls_back_when_repo_delete_raises():
    session = FakeSession()
    project_repo = InMemoryProjectRepository()
    project = _seed_project(project_repo)
    activity_repo = _ExplodingActivityRepo(fail_on_delete=True)
    activity = _seed_activity(activity_repo, project.id)
    service = ActivityService(
        activity_repo=activity_repo, project_repo=project_repo, session=session
    )

    with pytest.raises(RuntimeError):
        service.delete(activity.id)

    assert session.rolled_back is True
