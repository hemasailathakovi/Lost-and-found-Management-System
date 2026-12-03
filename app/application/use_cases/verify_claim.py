from typing import Optional
from app.domain.entities.claim import Claim, ClaimStatus
from app.domain.repositories.claim_repository import ClaimRepository
from app.domain.repositories.item_repository import ItemRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.notification_repository import NotificationRepository
from app.domain.entities.item import ItemStatus
from app.domain.entities.notification import Notification
from app.core.exceptions import NotFoundException


class VerifyClaimUseCase:
    def __init__(
        self,
        claim_repository: ClaimRepository,
        item_repository: ItemRepository,
        user_repository: Optional[UserRepository] = None,
        notification_repository: Optional[NotificationRepository] = None
    ):
        self.claim_repository = claim_repository
        self.item_repository = item_repository
        self.user_repository = user_repository
        self.notification_repository = notification_repository

    def execute(self, claim_id: int, approved: bool) -> Claim:
        claim = self.claim_repository.find_by_id(claim_id)
        if not claim:
            raise NotFoundException(f"Claim with id {claim_id} not found")
        
        status = ClaimStatus.APPROVED if approved else ClaimStatus.REJECTED
        updated_claim = self.claim_repository.update_status(claim_id, status)
        
        item = self.item_repository.find_by_id(claim.item_id)
        
        if approved and item:
            item.status = ItemStatus.CLAIMED
            self.item_repository.update(item)
            
            # Send mutual notifications if notification repository and user repository are available
            if self.notification_repository and self.user_repository:
                finder = self.user_repository.find_by_id(item.user_id)
                claimant = self.user_repository.find_by_id(claim.claimant_id)
                
                finder_name = finder.name if finder else "Item Finder"
                finder_email = finder.email if finder else "N/A"
                owner_name = claimant.name if claimant else "Owner / Claimant"
                owner_email = claimant.email if claimant else "N/A"
                
                # 1. Notification for the Finder (person who reported the item)
                finder_msg = (
                    f"The ownership claim for '{item.name}' has been verified & approved by admin! "
                    f"Please contact the owner {owner_name} ({owner_email}) to arrange return of the item. "
                    f"Once handed over, please click 'Confirm Return'."
                )
                self.notification_repository.save(Notification(
                    id=None,
                    user_id=item.user_id,
                    title=f"Claim Approved: Return '{item.name}'",
                    message=finder_msg,
                    item_id=item.id,
                    claim_id=claim.id,
                    contact_name=owner_name,
                    contact_email=owner_email
                ))
                
                # 2. Notification for the Claimant / Owner (person who claimed it)
                owner_msg = (
                    f"Great news! Your ownership claim for '{item.name}' has been approved by admin. "
                    f"Please contact {finder_name} ({finder_email}) who found your item to collect it. "
                    f"Once received, please confirm the handover."
                )
                self.notification_repository.save(Notification(
                    id=None,
                    user_id=claim.claimant_id,
                    title=f"Claim Approved: Collect Your '{item.name}'",
                    message=owner_msg,
                    item_id=item.id,
                    claim_id=claim.id,
                    contact_name=finder_name,
                    contact_email=finder_email
                ))
        elif not approved and item and self.notification_repository:
            # Notification for claimant on rejection
            self.notification_repository.save(Notification(
                id=None,
                user_id=claim.claimant_id,
                title=f"Claim Rejected for '{item.name}'",
                message=f"Your claim on '{item.name}' was not approved. If you have additional bill photos or proof, please submit a new claim.",
                item_id=item.id,
                claim_id=claim.id
            ))
        
        return updated_claim
