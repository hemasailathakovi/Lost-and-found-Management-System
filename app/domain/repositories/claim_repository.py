from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.claim import Claim, ClaimStatus


class ClaimRepository(ABC):
    @abstractmethod
    def save(self, claim: Claim) -> Claim:
        pass

    @abstractmethod
    def find_by_id(self, claim_id: int) -> Optional[Claim]:
        pass

    @abstractmethod
    def find_all(self) -> List[Claim]:
        pass

    @abstractmethod
    def find_by_item_id(self, item_id: int) -> List[Claim]:
        pass

    @abstractmethod
    def find_by_claimant_id(self, claimant_id: int) -> List[Claim]:
        pass

    @abstractmethod
    def find_by_status(self, status: ClaimStatus) -> List[Claim]:
        pass

    @abstractmethod
    def update_status(self, claim_id: int, status: ClaimStatus) -> Optional[Claim]:
        pass

    @abstractmethod
    def delete(self, claim_id: int) -> bool:
        pass
