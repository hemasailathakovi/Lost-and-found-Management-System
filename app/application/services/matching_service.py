from typing import List, Optional
from app.infrastructure.ai.embedding_service import EmbeddingService
from app.domain.repositories.item_repository import ItemRepository
from app.domain.entities.item import Item


class MatchingService:
    def __init__(self, embedding_service: EmbeddingService, item_repository: ItemRepository):
        self.embedding_service = embedding_service
        self.item_repository = item_repository

    def find_matches(
        self,
        image_path: Optional[str] = None,
        category: Optional[str] = None,
        name: Optional[str] = None,
        top_n: int = 10
    ) -> List[dict]:
        # Determine search type and get items
        items = self._get_filtered_items(category, name)
        
        # If no image provided, return text-based matches with default scores
        if not image_path:
            matches = []
            for item in items:
                # For text-only search, assign score based on name match if provided
                if name:
                    score = self._text_similarity(name, item.name)
                else:
                    score = 1.0  # Default score for category-only search
                matches.append({
                    "item": item,
                    "score": score
                })
            matches.sort(key=lambda x: x["score"], reverse=True)
            return matches[:top_n]
        
        # Image-based search with optional filters
        query_embedding = self.embedding_service.generate_embedding(image_path)
        
        matches = []
        for item in items:
            score = self._cosine_similarity(query_embedding, item.embedding)
            
            # Boost score if name matches
            if name and name.lower() in item.name.lower():
                score = min(score + 0.2, 1.0)  # Boost by 20% but cap at 1.0
            
            matches.append({
                "item": item,
                "score": score
            })
        
        matches.sort(key=lambda x: x["score"], reverse=True)
        return matches[:top_n]
    
    def _get_filtered_items(self, category: Optional[str] = None, name: Optional[str] = None) -> List[Item]:
        """Get items filtered by category and/or name"""
        items = self.item_repository.find_all()
        
        if category:
            items = [item for item in items if item.category == category]
        
        if name:
            items = [item for item in items if name.lower() in item.name.lower()]
        
        return items
    
    @staticmethod
    def _text_similarity(query: str, target: str) -> float:
        """Calculate simple text similarity based on substring match"""
        query_lower = query.lower()
        target_lower = target.lower()
        
        if query_lower == target_lower:
            return 1.0
        elif query_lower in target_lower:
            return 0.8
        elif target_lower in query_lower:
            return 0.7
        else:
            # Check for partial word matches
            query_words = set(query_lower.split())
            target_words = set(target_lower.split())
            common_words = query_words.intersection(target_words)
            
            if common_words:
                return len(common_words) / max(len(query_words), len(target_words))
            return 0.0

    @staticmethod
    def _cosine_similarity(vector_a: List[float], vector_b: List[float]) -> float:
        dot_product = sum(a * b for a, b in zip(vector_a, vector_b))
        magnitude_a = sum(a * a for a in vector_a) ** 0.5
        magnitude_b = sum(b * b for b in vector_b) ** 0.5
        
        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0
        
        return dot_product / (magnitude_a * magnitude_b)
