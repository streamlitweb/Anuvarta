"""Encapsulates embedding generation. Route handlers and other services must
not import sentence_transformers directly — this is the single seam through
which embedding models can be swapped later."""

import threading

_model_lock = threading.Lock()
_model_cache: dict[str, object] = {}


def _get_model(model_name: str):
    if model_name not in _model_cache:
        with _model_lock:
            if model_name not in _model_cache:
                from sentence_transformers import SentenceTransformer

                _model_cache[model_name] = SentenceTransformer(model_name)
    return _model_cache[model_name]


class EmbeddingService:
    def __init__(self, model_name: str):
        self._model_name = model_name

    def embed_text(self, text: str) -> list[float]:
        model = _get_model(self._model_name)
        vector = model.encode(text or "", normalize_embeddings=True)
        return vector.tolist()

    def build_interest_text(self, bio: str, interests: list[str], extracted: dict | None) -> str:
        parts = [bio or ""]
        if interests:
            parts.append("Interests: " + ", ".join(interests))
        if extracted:
            for field in ("personality_traits", "values", "lifestyle"):
                values = extracted.get(field) or []
                if values:
                    parts.append(f"{field.replace('_', ' ').title()}: " + ", ".join(values))
        return "\n".join(p for p in parts if p.strip())

    def build_preference_text(self, looking_for: str, extracted: dict | None) -> str:
        parts = [looking_for or ""]
        if extracted:
            for field in (
                "desired_partner_traits",
                "desired_partner_interests",
                "desired_partner_lifestyle",
            ):
                values = extracted.get(field) or []
                if values:
                    parts.append(f"{field.replace('_', ' ').title()}: " + ", ".join(values))
        return "\n".join(p for p in parts if p.strip())
