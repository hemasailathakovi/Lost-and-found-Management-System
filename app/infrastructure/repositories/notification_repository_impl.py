from typing import List, Optional
from sqlalchemy.orm import Session
from app.domain.repositories.notification_repository import NotificationRepository
from app.domain.entities.notification import Notification
from app.infrastructure.database.models import NotificationModel


class SQLAlchemyNotificationRepository(NotificationRepository):
    def __init__(self, db: Session):
        self.db = db

    def save(self, notification: Notification) -> Notification:
        db_notification = NotificationModel(
            user_id=notification.user_id,
            title=notification.title,
            message=notification.message,
            item_id=notification.item_id,
            claim_id=notification.claim_id,
            contact_name=notification.contact_name,
            contact_email=notification.contact_email,
            is_read=1 if notification.is_read else 0,
            created_at=notification.created_at
        )
        self.db.add(db_notification)
        self.db.commit()
        self.db.refresh(db_notification)
        return self._to_entity(db_notification)

    def find_by_id(self, notification_id: int) -> Optional[Notification]:
        db_n = self.db.query(NotificationModel).filter(NotificationModel.id == notification_id).first()
        return self._to_entity(db_n) if db_n else None

    def find_by_user_id(self, user_id: int) -> List[Notification]:
        db_notifications = self.db.query(NotificationModel).filter(
            NotificationModel.user_id == user_id
        ).order_by(NotificationModel.created_at.desc()).all()
        return [self._to_entity(n) for n in db_notifications]

    def mark_as_read(self, notification_id: int) -> Optional[Notification]:
        db_n = self.db.query(NotificationModel).filter(NotificationModel.id == notification_id).first()
        if not db_n:
            return None
        db_n.is_read = 1
        self.db.commit()
        self.db.refresh(db_n)
        return self._to_entity(db_n)

    def _to_entity(self, db_n: NotificationModel) -> Notification:
        return Notification(
            id=db_n.id,
            user_id=db_n.user_id,
            title=db_n.title,
            message=db_n.message,
            item_id=db_n.item_id,
            claim_id=db_n.claim_id,
            contact_name=db_n.contact_name,
            contact_email=db_n.contact_email,
            is_read=bool(db_n.is_read),
            created_at=db_n.created_at
        )
