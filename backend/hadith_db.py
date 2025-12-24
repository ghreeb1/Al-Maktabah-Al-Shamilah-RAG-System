import os
import json
import numpy as np
from typing import List, Dict, Optional

_embeddings: Optional[np.ndarray] = None
_metadata: Optional[List[Dict]] = None
_base_dir: Optional[str] = None

def load(base_dir: Optional[str] = None) -> bool:
    global _embeddings, _metadata, _base_dir
    if base_dir is None:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        _base_dir = os.path.join(current_dir, "Hadith_db")
    else:
        _base_dir = base_dir

    try:
        emb_path = os.path.join(_base_dir, "embeddings.npy")
        meta_path = os.path.join(_base_dir, "metadata.json")
        if not os.path.exists(emb_path) or not os.path.exists(meta_path):
            _embeddings = None
            _metadata = None
            return False

        _embeddings = np.load(emb_path)
        with open(meta_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("data", [])
        _metadata = items
        return True
    except Exception:
        _embeddings = None
        _metadata = None
        return False

def is_ready() -> bool:
    return _embeddings is not None and _metadata is not None and len(_metadata) == _embeddings.shape[0]

def count() -> int:
    try:
        return len(_metadata) if _metadata is not None else 0
    except Exception:
        return 0

def _cosine_sim(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a_norm = a / (np.linalg.norm(a) + 1e-12)
    b_norm = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-12)
    return b_norm @ a_norm

def search(query_embedding: np.ndarray, top_k: int = 10) -> List[Dict]:
    if not is_ready():
        return []
    scores = _cosine_sim(query_embedding, _embeddings)
    idx = np.argsort(-scores)[:top_k]
    results: List[Dict] = []
    for i in idx.tolist():
        m = _metadata[i]
        results.append({
            "content": m.get("text", ""),
            "source": "HadithDB",
            "book_name": m.get("collection", "Unknown"),
            "type": "hadith",
            "relevance_score": float(scores[i]),
            "hadith_info": {
                "hadith_number": m.get("hadith_number"),
                "chapter": m.get("chapter"),
                "hadith_id": m.get("id")
            }
        })
    return results

