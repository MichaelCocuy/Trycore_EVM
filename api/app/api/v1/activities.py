from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_activity_service
from app.domain.evm import calculate
from app.domain.status import cost_message, schedule_message
from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityResponse, ActivityUpdate
from app.schemas.evm import EvmSchema
from app.services.activity_service import ActivityService


def _activity_to_response(activity: Activity) -> ActivityResponse:
    result = calculate(
        bac=activity.bac,
        planned_percent=activity.planned_percent,
        actual_percent=activity.actual_percent,
        actual_cost=activity.actual_cost,
    )
    evm = EvmSchema(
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
    return ActivityResponse(
        id=activity.id,
        project_id=activity.project_id,
        name=activity.name,
        bac=activity.bac,
        planned_percent=activity.planned_percent,
        actual_percent=activity.actual_percent,
        actual_cost=activity.actual_cost,
        created_at=activity.created_at,
        updated_at=activity.updated_at,
        evm=evm,
    )


router = APIRouter(prefix="/api/v1", tags=["activities"])


@router.post(
    "/projects/{project_id}/activities",
    response_model=ActivityResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create activity inside a project",
)
def create_activity(
    project_id: UUID,
    payload: ActivityCreate,
    service: ActivityService = Depends(get_activity_service),
):
    activity = service.create(project_id, payload)
    return _activity_to_response(activity)


@router.get(
    "/projects/{project_id}/activities",
    response_model=list[ActivityResponse],
    summary="List activities of a project with EVM",
)
def list_activities(project_id: UUID, service: ActivityService = Depends(get_activity_service)):
    return [_activity_to_response(a) for a in service.list_by_project(project_id)]


@router.patch(
    "/activities/{activity_id}",
    response_model=ActivityResponse,
    summary="Update activity",
)
def update_activity(
    activity_id: UUID,
    payload: ActivityUpdate,
    service: ActivityService = Depends(get_activity_service),
):
    return _activity_to_response(service.update(activity_id, payload))


@router.delete(
    "/activities/{activity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete activity",
)
def delete_activity(activity_id: UUID, service: ActivityService = Depends(get_activity_service)):
    service.delete(activity_id)
