from __future__ import annotations
from typing import List

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("cl100k_base")
except Exception:
    _ENC = None

DEFAULT_MAX=1200
DEFAULT_OVERLAP=150

def _token_len(s: str) -> int:
    if _ENC:
        return len(_ENC.encode(s, disallowed_special=()))
    return max(1, len(s)//4)

def chunk_text(text: str, max_tokens: int=DEFAULT_MAX, overlap: int=DEFAULT_OVERLAP) -> List[str]:
    if _token_len(text) <= max_tokens:
        return [text]
    words = text.split()
    chunks, cur, cur_len = [], [], 0
    for w in words:
        tl = _token_len(w + " ")
        if cur_len + tl > max_tokens:
            chunks.append(" ".join(cur))
            ov = []
            ov_len = 0
            for tok in reversed(cur):
                if ov_len + _token_len(tok+" ") > overlap:
                    break
                ov.append(tok)
                ov_len += _token_len(tok+" ")
            cur = list(reversed(ov))
            cur_len = sum(_token_len(t+" ") for t in cur)
        cur.append(w)
        cur_len += tl
    if cur:
        chunks.append(" ".join(cur))
    return chunks
