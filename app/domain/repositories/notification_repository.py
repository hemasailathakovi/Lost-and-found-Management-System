from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.notification import Notification


class NotificationRepository(ABC):
    @abstractmethod
    def save(self, notification: Notification) -> Notification:
        pass

    @abstractmethod
    def find_by_id(self, notification_id: int) -> Optional[Notification]:
        pass

    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[Notification]:
        pass

    @abstractmethod
    def mark_as_read(self, notification_id: int) -> Optional[Notification]:
        pass
