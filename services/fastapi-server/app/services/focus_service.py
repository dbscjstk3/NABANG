import logging
import redis.asyncio as redis
from typing import List
from app_config import settings
from app.models.focus import FocusRequest, FocusResponse

logger = logging.getLogger("focus-service")

class FocusService:
    def __init__(self):
        self._redis = redis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )
    
    async def get_focus_scores(self, request: FocusRequest) -> List[FocusResponse]:
        """
        여러 device_id의 집중도 점수를 조회합니다.
        Redis에서 최신 집중도 데이터를 가져와 반환합니다.
        """
        try:
            focus_responses = []
            
            for device_id in request.device_ids:
                try:
                    # Redis에서 해당 device_id의 최신 데이터 조회
                    entries = await self._redis.xrevrange(settings.REDIS_STREAM_KEY, count=1000)
                    
                    focus_score = 0  # 기본값
                    for _, fields in entries:
                        if fields.get("device_id") == device_id:
                            # concentration 값을 집중도 점수로 변환 (0-100 범위)
                            concentration = float(fields.get("concentration", 0))
                            # 0.0-10.0 범위를 0-100으로 변환
                            focus_score = int((concentration / 10.0) * 100)
                            break
                    
                    focus_responses.append(FocusResponse(
                        device_id=device_id,
                        focus_score=focus_score
                    ))
                    
                except Exception as e:
                    logger.error(f"Device {device_id} 집중도 조회 실패: {e}")
                    # 에러가 발생해도 기본값으로 응답
                    focus_responses.append(FocusResponse(
                        device_id=device_id,
                        focus_score=0
                    ))
            
            return focus_responses
            
        except Exception as e:
            logger.error(f"집중도 조회 서비스 오류: {e}")
            raise e
