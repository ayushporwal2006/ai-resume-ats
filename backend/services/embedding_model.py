from typing import TYPE_CHECKING

from backend.core.config import (
    SENTENCE_TRANSFORMER_BACKEND,
    SENTENCE_TRANSFORMER_MODEL,
    SENTENCE_TRANSFORMER_MODEL_FILE,
)

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


def load_sentence_transformer() -> "SentenceTransformer":
    from sentence_transformers import SentenceTransformer

    model_kwargs = (
        {"file_name": SENTENCE_TRANSFORMER_MODEL_FILE}
        if SENTENCE_TRANSFORMER_MODEL_FILE
        else None
    )
    return SentenceTransformer(
        SENTENCE_TRANSFORMER_MODEL,
        backend=SENTENCE_TRANSFORMER_BACKEND,
        model_kwargs=model_kwargs,
    )
