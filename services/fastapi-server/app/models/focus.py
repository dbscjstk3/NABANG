from pydantic import BaseModel
from typing import List

class FocusRequest(BaseModel):
    device_ids: List[str]

class FocusResponse(BaseModel):
    device_id: str
    focus_score: int
