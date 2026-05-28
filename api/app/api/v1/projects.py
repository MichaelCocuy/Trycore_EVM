from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_project_service
from app.domain.evm import ActivityInputs, consolidate
from app.domain.status import cost_message, schedule_message
from app.schemas.evm import EvmSchema
from app.schemas.project import ProjectCreate, ProjectDetail, ProjectSummary, ProjectUpdate
from app.services.project_service import ProjectService

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


def _build_evm_for_project(project) -> EvmSchema:
    inputs = [
        ActivityInputs(
            bac=a.bac,
            planned_percent=a.planned_percent,
            actual_percent=a.actual_percent,
            actual_cost=a.actual_cost,
        )
        for a in project.activities
    ]
    result = consolidate(inputs)
    return EvmSchema(
        pv=result.pv,
        ev=result.ev,
        cv=result.cv,
        sv=result.sv,
        cpi=result.cpi,
        spi=result.spi,
        eac=result.eac,
        vac=result.vac,
        cost_status=result.cost_status,
        cost_message=cost_message(result.cost_status),
        schedule_status=result.schedule_status,
        schedule_message=schedule_message(result.schedule_status),
    )


def _project_to_detail(project, evm: EvmSchema) -> ProjectDetail:
    return ProjectDetail(
        id=project.id,
        name=project.name,
        description=project.description,
        created_at=project.created_at,
        updated_at=project.updated_at,
        activity_count=len(project.activities),
        evm=evm,
    )


@router.post(
    "", response_model=ProjectSummary, status_code=status.HTTP_201_CREATED, summary="Create project"
)
def create_project(payload: ProjectCreate, service: ProjectService = Depends(get_project_service)):
    return service.create(payload)


@router.get("", response_model=list[ProjectSummary], summary="List projects")
def list_projects(service: ProjectService = Depends(get_project_service)):
    return service.list_all()


@router.get(
    "/{project_id}", response_model=ProjectDetail, summary="Get project with consolidated EVM"
)
def get_project(project_id: UUID, service: ProjectService = Depends(get_project_service)):
    project = service.get(project_id)
    return _project_to_detail(project, _build_evm_for_project(project))


@router.patch("/{project_id}", response_model=ProjectSummary, summary="Update project")
def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    service: ProjectService = Depends(get_project_service),
):
    return service.update(project_id, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete project")
def delete_project(project_id: UUID, service: ProjectService = Depends(get_project_service)):
    service.delete(project_id)
