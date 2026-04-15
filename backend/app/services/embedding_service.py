import hashlib
import os
from typing import List, Tuple

import numpy as np

from app.core.config import settings

try:
    import faiss  # type: ignore

    FAISS_AVAILABLE = True
except Exception:
    faiss = None
    FAISS_AVAILABLE = False


EMBED_DIM = 128


def _text_to_embedding(text: str) -> np.ndarray:
    vector = np.zeros(EMBED_DIM, dtype="float32")
    for token in text.lower().split():
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        idx = digest[0] % EMBED_DIM
        value = (digest[1] / 255.0) * 2 - 1
        vector[idx] += value
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
    return vector


class EmbeddingStore:
    def __init__(self):
        data_dir = settings.backend_root / "app" / "data"
        os.makedirs(data_dir, exist_ok=True)
        self.index_path = str(settings.backend_root / settings.faiss_index_path)
        self.meta_path = str(settings.backend_root / settings.faiss_meta_path)
        self.vector_path = str(settings.backend_root / settings.vector_store_path)
        self.meta: List[int] = np.load(self.meta_path, allow_pickle=True).tolist() if os.path.exists(self.meta_path) else []
        self.vectors = (
            np.load(self.vector_path).astype("float32")
            if os.path.exists(self.vector_path)
            else np.empty((0, EMBED_DIM), dtype="float32")
        )
        if self.vectors.ndim == 1:
            self.vectors = self.vectors.reshape(1, -1)
        if len(self.meta) != len(self.vectors):
            self.meta = []
            self.vectors = np.empty((0, EMBED_DIM), dtype="float32")
        self.index = None
        self._refresh_index()

    def upsert(self, candidate_id: int, text: str):
        emb = _text_to_embedding(text).reshape(1, -1)
        if candidate_id in self.meta:
            idx = self.meta.index(candidate_id)
            self.vectors[idx] = emb[0]
        else:
            self.vectors = np.vstack([self.vectors, emb])
            self.meta.append(candidate_id)
        self._refresh_index()
        self._persist()

    def search(self, query: str, top_k: int = 10) -> List[Tuple[int, float]]:
        if len(self.meta) == 0:
            return []
        q = _text_to_embedding(query).reshape(1, -1)
        if FAISS_AVAILABLE and self.index is not None and self.index.ntotal > 0:
            scores, ids = self.index.search(q, top_k)
            raw = [(int(idx), float(score)) for score, idx in zip(scores[0], ids[0])]
        else:
            scores = (self.vectors @ q.T).reshape(-1)
            idxs = np.argsort(-scores)[:top_k]
            raw = [(int(i), float(scores[i])) for i in idxs]

        results = []
        seen = set()
        for idx, score in raw:
            if idx == -1 or idx >= len(self.meta):
                continue
            cid = self.meta[idx]
            if cid in seen:
                continue
            seen.add(cid)
            results.append((cid, score))
        return results

    def _persist(self):
        if FAISS_AVAILABLE and self.index is not None:
            faiss.write_index(self.index, self.index_path)
        np.save(self.vector_path, self.vectors)
        np.save(self.meta_path, np.array(self.meta, dtype=object))

    def _refresh_index(self):
        if not FAISS_AVAILABLE:
            self.index = None
            return
        self.index = faiss.IndexFlatIP(EMBED_DIM)
        if len(self.vectors) > 0:
            self.index.add(self.vectors)
