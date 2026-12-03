from abc import ABC, abstractmethod
from typing import List


class EmbeddingService(ABC):
    @abstractmethod
    def generate_embedding(self, image_path: str) -> List[float]:
        pass
