import httpx

from fastapi import APIRouter, HTTPException

from app.schemas.hunar import CreateCallRequest
from app.services.hunar_service import HunarService


router = APIRouter(tags=["Hunar"])

hunar_service = HunarService()


@router.get("/agents")
async def list_agents():
    return await hunar_service.list_agents()


@router.get("/calls/{call_id}")
async def get_call(call_id: str):
    return await hunar_service.get_call(call_id)


@router.post("/calls")
async def create_call(payload: CreateCallRequest):
    try:
        return await hunar_service.create_call(
            agent_id=payload.agent_id,
            callee_name=payload.callee_name,
            mobile_number=payload.mobile_number,
            custom_data=payload.custom_data,
        )

    except httpx.HTTPStatusError as exc:
        try:
            error_body = exc.response.json()
        except ValueError:
            error_body = {
                "message": "Hunar API request failed"
            }

        raise HTTPException(
            status_code=exc.response.status_code,
            detail=error_body,
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Hunar API",
        )