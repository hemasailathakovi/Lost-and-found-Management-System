import pytest
from app.domain.entities.item import Item, ItemType, ItemStatus
from app.application.services.matching_service import MatchingService


def test_cosine_similarity():
    service = MatchingService(None, None)
    
    vector_a = [1.0, 2.0, 3.0]
    vector_b = [1.0, 2.0, 3.0]
    
    similarity = service._cosine_similarity(vector_a, vector_b)
    assert similarity == 1.0


def test_cosine_similarity_different_vectors():
    service = MatchingService(None, None)
    
    vector_a = [1.0, 0.0, 0.0]
    vector_b = [0.0, 1.0, 0.0]
    
    similarity = service._cosine_similarity(vector_a, vector_b)
    assert similarity == 0.0


def test_cosine_similarity_zero_vector():
    service = MatchingService(None, None)
    
    vector_a = [0.0, 0.0, 0.0]
    vector_b = [1.0, 2.0, 3.0]
    
    similarity = service._cosine_similarity(vector_a, vector_b)
    assert similarity == 0.0


def test_item_entity_creation():
    item = Item(
        id=None,
        user_id=1,
        item_type=ItemType.LOST,
        name="Test Item",
        category="Electronics",
        description="A test item",
        location="Test Location",
        date=None,
        image_path="/path/to/image.jpg",
        embedding=[0.1, 0.2, 0.3]
    )
    
    assert item.name == "Test Item"
    assert item.item_type == ItemType.LOST
    assert item.status == ItemStatus.ACTIVE
