import pytest
from app.domain.entities.item import Item, ItemType, ItemStatus
from datetime import datetime


def test_item_creation():
    item = Item(
        id=None,
        user_id=1,
        item_type=ItemType.LOST,
        name="Lost Phone",
        category="Electronics",
        description="Black iPhone 13",
        location="Central Station",
        date=datetime.utcnow(),
        image_path="/uploads/phone.jpg",
        embedding=[0.1, 0.2, 0.3]
    )
    
    assert item.name == "Lost Phone"
    assert item.item_type == ItemType.LOST
    assert item.category == "Electronics"
    assert item.status == ItemStatus.ACTIVE


def test_item_status_update():
    item = Item(
        id=1,
        user_id=1,
        item_type=ItemType.FOUND,
        name="Found Wallet",
        category="Accessories",
        description="Brown leather wallet",
        location="Library",
        date=datetime.utcnow(),
        image_path="/uploads/wallet.jpg",
        embedding=[0.4, 0.5, 0.6],
        status=ItemStatus.ACTIVE
    )
    
    item.status = ItemStatus.CLAIMED
    assert item.status == ItemStatus.CLAIMED
    
    item.status = ItemStatus.RETURNED
    assert item.status == ItemStatus.RETURNED


def test_item_types():
    lost_item = Item(
        id=None,
        user_id=1,
        item_type=ItemType.LOST,
        name="Lost Keys",
        category="Accessories",
        description="Car keys",
        location="Parking",
        date=datetime.utcnow(),
        image_path="/uploads/keys.jpg",
        embedding=[0.1, 0.2, 0.3]
    )
    
    found_item = Item(
        id=None,
        user_id=2,
        item_type=ItemType.FOUND,
        name="Found Keys",
        category="Accessories",
        description="Car keys",
        location="Parking",
        date=datetime.utcnow(),
        image_path="/uploads/keys2.jpg",
        embedding=[0.1, 0.2, 0.3]
    )
    
    assert lost_item.item_type == ItemType.LOST
    assert found_item.item_type == ItemType.FOUND
