from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.infrastructure.database.database import get_db
from app.infrastructure.repositories.notification_repository_impl import SQLAlchemyNotificationRepository
from app.presentation.schemas.notification_schema import NotificationResponse
from app.presentation.routes.auth_routes import get_current_user
from app.domain.entities.user import User
from app.core.exceptions import NotFoundException

router = APIRouter(prefix="/api/v1/notifications", tags=["Notifications"])


@router.get("/my", response_model=List[NotificationResponse])
def get_my_notifications(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    user_id = current_user.id if current_user else 1
    repo = SQLAlchemyNotificationRepository(db)
    notifications = repo.find_by_user_id(user_id)
    return [
        NotificationResponse(
            id=n.id,
            user_id=n.user_id,
            title=n.title,
            message=n.message,
            item_id=n.item_id,
            claim_id=n.claim_id,
            contact_name=n.contact_name,
            contact_email=n.contact_email,
            is_read=n.is_read,
            created_at=n.created_at
        )
        for n in notifications
    ]


@router.put("/{notification_id}/read", response_model=NotificationResponse)
def mark_read(
    notification_id: int,
    db: Session = Depends(get_db)
):
    repo = SQLAlchemyNotificationRepository(db)
    updated = repo.mark_as_read(notification_id)
    if not updated:
        raise NotFoundException(f"Notification with id {notification_id} not found")
    
    return NotificationResponse(
        id=updated.id,
        user_id=updated.user_id,
        title=updated.title,
        message=updated.message,
        item_id=updated.item_id,
        claim_id=updated.claim_id,
        contact_name=updated.contact_name,
        contact_email=updated.contact_email,
        is_read=updated.is_read,
        created_at=updated.created_at
    )
