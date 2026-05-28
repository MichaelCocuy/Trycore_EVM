from uuid import uuid4

import pytest

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.errors import NotFoundError
from app.services.project_service import ProjectService
from tests.unit.services.fakes import FakeSession, InMemoryProjectRepository


def _seed_project(repo: InMemoryProjectRepository, **overrides) -> Project:
    project = Project(
        name=overrides.get("name", "Seed"),
        description=overrides.get("description", None),
    )
    project.id = overrides.get("id", uuid4())
    repo.save(project)
    return project


def test_create_project_persists_and_commits():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    service = ProjectService(repo=repo, session=session)

    project = service.create(ProjectCreate(name="Demo", description="x"))

    assert project.id is not None
    assert session.committed is True
    assert repo.get(project.id) is project


def test_get_unknown_project_raises_not_found():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    service = ProjectService(repo=repo, session=session)

    with pytest.raises(NotFoundError):
        service.get(uuid4())


def test_get_existing_project_returns_it():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    seeded = _seed_project(repo)
    service = ProjectService(repo=repo, session=session)

    assert service.get(seeded.id) is seeded


def test_list_all_returns_every_saved_project():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    a = _seed_project(repo, name="A")
    b = _seed_project(repo, name="B")
    service = ProjectService(repo=repo, session=session)

    items = service.list_all()

    assert {p.id for p in items} == {a.id, b.id}


def test_update_project_changes_fields_and_commits():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    seeded = _seed_project(repo, name="Old", description="Old desc")
    service = ProjectService(repo=repo, session=session)

    updated = service.update(
        seeded.id, ProjectUpdate(name="New", description="New desc")
    )

    assert updated.name == "New"
    assert updated.description == "New desc"
    assert session.committed is True


def test_update_project_with_partial_payload_keeps_other_fields():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    seeded = _seed_project(repo, name="Original", description="Original desc")
    service = ProjectService(repo=repo, session=session)

    updated = service.update(seeded.id, ProjectUpdate(name="Renamed"))

    assert updated.name == "Renamed"
    assert updated.description == "Original desc"


def test_update_unknown_project_raises_not_found():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    service = ProjectService(repo=repo, session=session)

    with pytest.raises(NotFoundError):
        service.update(uuid4(), ProjectUpdate(name="X"))


def test_delete_project_removes_it_and_commits():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    seeded = _seed_project(repo)
    service = ProjectService(repo=repo, session=session)

    service.delete(seeded.id)

    assert repo.get(seeded.id) is None
    assert session.committed is True


def test_delete_unknown_project_raises_not_found():
    session = FakeSession()
    repo = InMemoryProjectRepository()
    service = ProjectService(repo=repo, session=session)

    with pytest.raises(NotFoundError):
        service.delete(uuid4())


class _ExplodingRepo(InMemoryProjectRepository):
    def __init__(self, *, fail_on_save: bool = False, fail_on_delete: bool = False):
        super().__init__()
        self._fail_on_save = fail_on_save
        self._fail_on_delete = fail_on_delete

    def save(self, project):
        if self._fail_on_save:
            raise RuntimeError("boom-save")
        return super().save(project)

    def delete(self, project_id):
        if self._fail_on_delete:
            raise RuntimeError("boom-delete")
        return super().delete(project_id)


def test_create_rolls_back_when_repo_save_raises():
    session = FakeSession()
    repo = _ExplodingRepo(fail_on_save=True)
    service = ProjectService(repo=repo, session=session)

    with pytest.raises(RuntimeError):
        service.create(ProjectCreate(name="X", description=None))

    assert session.committed is False
    assert session.rolled_back is True


def test_update_rolls_back_when_repo_save_raises():
    session = FakeSession()
    repo = _ExplodingRepo(fail_on_save=False)
    seeded = _seed_project(repo)
    repo._fail_on_save = True
    service = ProjectService(repo=repo, session=session)

    with pytest.raises(RuntimeError):
        service.update(seeded.id, ProjectUpdate(name="Y"))

    assert session.rolled_back is True


def test_delete_rolls_back_when_repo_delete_raises():
    session = FakeSession()
    repo = _ExplodingRepo(fail_on_delete=True)
    seeded = _seed_project(repo)
    service = ProjectService(repo=repo, session=session)

    with pytest.raises(RuntimeError):
        service.delete(seeded.id)

    assert session.rolled_back is True
