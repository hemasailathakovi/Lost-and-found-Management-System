from typing import List
import torch
import clip
from PIL import Image
from app.infrastructure.ai.embedding_service import EmbeddingService


class CLIPEmbeddingService(EmbeddingService):
    def __init__(self, device: str = "cpu"):
        self.device = device
        self.model, self.preprocess = clip.load("ViT-B/32", device=device)

    def generate_embedding(self, image_path: str) -> List[float]:
        image = self._preprocess_image(image_path)
        with torch.no_grad():
            image_features = self.model.encode_image(image)
        return image_features.cpu().numpy().tolist()[0]

    def _preprocess_image(self, image_path: str):
        image = Image.open(image_path).convert("RGB")
        return self.preprocess(image).unsqueeze(0).to(self.device)
