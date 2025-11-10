from __future__ import annotations
import pathlib
from typing import List, Tuple
import numpy as np
import faiss
from .chunker import chunk_text

CODE_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".css", ".scss", ".html", ".md", ".json", ".yml", ".yaml"}

from rapidfuzz.utils import default_process

def embed(text: str, dim: int=768) -> np.ndarray:
    h = abs(hash(default_process(text)))
    rng = np.random.default_rng(h)
    return rng.standard_normal(dim, dtype=np.float32)

class CodeIndex:
    def __init__(self, repo_root: str, dim: int=768):
        self.repo = pathlib.Path(repo_root)
        self.dim = dim
        self.index = faiss.IndexFlatIP(dim)
        self.store: List[Tuple[str,int,str]] = []

    def build(self):
        vecs = []
        for p in self.repo.rglob('*'):
            if not p.is_file():
                continue
            if p.suffix.lower() in CODE_EXTS:
                rel = str(p.relative_to(self.repo))
                try:
                    text = p.read_text(encoding='utf-8', errors='ignore')
                except Exception:
                    continue
                chunks = chunk_text(text)
                for i, ch in enumerate(chunks):
                    v = embed(ch, self.dim)
                    vecs.append(v)
                    self.store.append((rel, i, ch))
        if vecs:
            mat = np.vstack(vecs)
            faiss.normalize_L2(mat)
            self.index.add(mat)

    def search(self, query: str, k: int=10) -> List[Tuple[str,int,str,float]]:
        if self.index.ntotal == 0:
            return []
        qv = embed(query, self.dim)
        qv = qv.reshape(1, -1).astype('float32')
        faiss.normalize_L2(qv)
        D, I = self.index.search(qv, k)
        out = []
        for d, i in zip(D[0], I[0]):
            if i == -1: continue
            rel, cid, ch = self.store[i]
            out.append((rel, cid, ch, float(d)))
        return out
