from typing import List, Optional
from app.application.services.matching_service import MatchingService


class SearchMatchesUseCase:
    def __init__(self, matching_service: MatchingService):
        self.matching_service = matching_service

    def execute(
        self,
        image_path: Optional[str] = None,
        category: Optional[str] = None,
        name: Optional[str] = None,
        top_n: int = 10
    ) -> List[dict]:
        return self.matching_service.find_matches(
            image_path=image_path,
            category=category,
            name=name,
            top_n=top_n
        )
