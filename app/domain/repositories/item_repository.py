from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.item import Item, ItemType, ItemStatus


class ItemRepository(ABC):
    @abstractmethod
    def save(self, item: Item) -> Item:
        pass

    @abstractmethod
    def find_by_id(self, item_id: int) -> Optional[Item]:
        pass

    @abstractmethod
    def find_all(self) -> List[Item]:
        pass

    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[Item]:
        pass

    @abstractmethod
    def find_by_type(self, item_type: ItemType) -> List[Item]:
        pass

    @abstractmethod
    def find_by_category(self, category: str) -> List[Item]:
        pass

    @abstractmethod
    def find_by_status(self, status: ItemStatus) -> List[Item]:
        pass

    @abstractmethod
    def delete(self, item_id: int) -> bool:
        pass

    @abstractmethod
    def update_status(self, item_id: int, status: ItemStatus) -> Optional[Item]:
        pass

    @abstractmethod
    def update(self, item: Item) -> Item:
        pass
