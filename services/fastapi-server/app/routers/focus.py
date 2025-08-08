from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging

from app.models.focus import FocusRequest, FocusResponse
from app.services.focus_service import FocusService

logger = logging.getLogger("focus-router")

router = APIRouter(
    prefix="/focus",
    tags=["focus"]
)

# 의존성 주입
def get_focus_service() -> FocusService:
    return FocusService()

@router.post("", response_model=List[FocusResponse])
async def get_focus_scores(
    request: FocusRequest,
    focus_service: FocusService = Depends(get_focus_service)
):
    """
    여러 device_id의 집중도 점수를 조회합니다.
    Redis에서 최신 집중도 데이터를 가져와 반환합니다.
    """
    try:
        return await focus_service.get_focus_scores(request)
    except Exception as e:
        logger.error(f"집중도 조회 API 오류: {e}")
        raise HTTPException(status_code=500, detail=f"집중도 조회 실패: {str(e)}")
