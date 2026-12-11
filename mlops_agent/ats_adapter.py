import re
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=1)
def _get_models():
    import spacy
    from sentence_transformers import SentenceTransformer

    from backend.core.config import SENTENCE_TRANSFORMER_MODEL

    try:
        nlp = spacy.load("en_core_web_md")
    except OSError:
        nlp = spacy.load("en_core_web_sm")

    return nlp, SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)


def _keywords(text: str) -> set[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9+#.-]{1,}", text.lower())
    return {word for word in words if len(word) >= 3}


def score_resume_jd(resume_text: str, job_description: str) -> float:
    """Score one resume/job pair with the ATS project's Sentence Transformer."""
    if not resume_text.strip() or not job_description.strip():
        return 0.0

    _, embedder = _get_models()
    resume_embedding = embedder.encode(resume_text[:5000], convert_to_tensor=False)
    jd_embedding = embedder.encode(job_description[:5000], convert_to_tensor=False)
    denominator = float(np.linalg.norm(resume_embedding) * np.linalg.norm(jd_embedding))
    semantic = float(np.dot(resume_embedding, jd_embedding) / denominator) if denominator else 0.0
    semantic = float(np.clip(semantic, 0.0, 1.0))

    resume_keywords = _keywords(resume_text)
    jd_keywords = _keywords(job_description)
    overlap = len(resume_keywords & jd_keywords) / len(jd_keywords) if jd_keywords else 0.0
    return round((semantic * 0.55 + overlap * 0.45) * 100.0, 4)
