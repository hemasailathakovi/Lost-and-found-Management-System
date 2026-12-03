from pydantic import BaseModel
from typing import Optional, List
from app.presentation.schemas.item_schema import ItemResponse


class MatchResult(BaseModel):
    item: ItemResponse
    score: float


class MatchSearchResponse(BaseModel):
    matches: List[MatchResult]
