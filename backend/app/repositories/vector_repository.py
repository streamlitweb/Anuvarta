"""ChromaDB access, isolated behind this repository so the vector store can
be changed later without touching matching/service logic. The frontend must
never talk to ChromaDB directly — only this module does.
"""

import threading

_client_lock = threading.Lock()
_client_cache: dict[str, object] = {}

INTEREST_COLLECTION = "user_interest_vectors"
PREFERENCE_COLLECTION = "user_preference_vectors"


def _get_client(persist_directory: str):
    if persist_directory not in _client_cache:
        with _client_lock:
            if persist_directory not in _client_cache:
                import chromadb

                _client_cache[persist_directory] = chromadb.PersistentClient(
                    path=persist_directory
                )
    return _client_cache[persist_directory]


class VectorRepository:
    def __init__(self, persist_directory: str):
        self._client = _get_client(persist_directory)
        self._interest_collection = self._client.get_or_create_collection(
            INTEREST_COLLECTION
        )
        self._preference_collection = self._client.get_or_create_collection(
            PREFERENCE_COLLECTION
        )

    @staticmethod
    def _doc_id(user_id: int) -> str:
        return str(user_id)

    def upsert_user_vectors(
        self,
        user_id: int,
        interest_vector: list[float],
        preference_vector: list[float],
        metadata: dict,
    ) -> None:
        doc_id = self._doc_id(user_id)
        # Metadata is intentionally limited to fields needed for eligibility
        # pre-filtering; no bio/looking-for text or PII is stored here.
        self._interest_collection.upsert(
            ids=[doc_id], embeddings=[interest_vector], metadatas=[metadata]
        )
        self._preference_collection.upsert(
            ids=[doc_id], embeddings=[preference_vector], metadatas=[metadata]
        )

    def delete_user_vectors(self, user_id: int) -> None:
        doc_id = self._doc_id(user_id)
        self._interest_collection.delete(ids=[doc_id])
        self._preference_collection.delete(ids=[doc_id])

    def query_similar_interests(
        self, preference_vector: list[float], n_results: int, where: dict | None = None
    ) -> list[dict]:
        """Given user A's preference vector, find candidates whose INTEREST
        vector is closest — i.e. who best matches what A is looking for."""
        results = self._interest_collection.query(
            query_embeddings=[preference_vector],
            n_results=n_results,
            where=where or None,
        )
        return self._format_results(results)

    def get_preference_vector(self, user_id: int) -> list[float] | None:
        result = self._preference_collection.get(
            ids=[self._doc_id(user_id)], include=["embeddings"]
        )
        embeddings = result.get("embeddings")
        if embeddings is None or len(embeddings) == 0:
            return None
        return list(embeddings[0])

    def get_interest_vector(self, user_id: int) -> list[float] | None:
        result = self._interest_collection.get(
            ids=[self._doc_id(user_id)], include=["embeddings"]
        )
        embeddings = result.get("embeddings")
        if embeddings is None or len(embeddings) == 0:
            return None
        return list(embeddings[0])

    @staticmethod
    def _format_results(results: dict) -> list[dict]:
        ids = results.get("ids", [[]])[0]
        distances = results.get("distances", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        formatted = []
        for i, doc_id in enumerate(ids):
            formatted.append(
                {
                    "user_id": int(doc_id),
                    "distance": distances[i] if i < len(distances) else None,
                    "metadata": metadatas[i] if i < len(metadatas) else {},
                }
            )
        return formatted
