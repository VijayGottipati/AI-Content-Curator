import re
from typing import List


def clean_text(value: str) -> str:
    if not value:
        return ""
    value = re.sub(r"\s+", " ", value).strip()
    return value


def chunk_text(text: str, chunk_size: int = 1800, overlap: int = 200) -> List[str]:
    cleaned = clean_text(text)
    if len(cleaned) <= chunk_size:
        return [cleaned] if cleaned else []
    chunks: List[str] = []
    start = 0
    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = max(0, end - overlap)
    return chunks


def safe_preview(text: str, limit: int = 500) -> str:
    return clean_text(text)[:limit]
