import sys
from types import SimpleNamespace

from backend.services import embedding_model


def test_load_sentence_transformer_uses_configured_backend(monkeypatch):
    call = {}

    class FakeSentenceTransformer:
        def __init__(self, model_name, **kwargs):
            call["model_name"] = model_name
            call.update(kwargs)

    monkeypatch.setitem(
        sys.modules,
        "sentence_transformers",
        SimpleNamespace(SentenceTransformer=FakeSentenceTransformer),
    )
    monkeypatch.setattr(embedding_model, "SENTENCE_TRANSFORMER_MODEL", "test-model")
    monkeypatch.setattr(embedding_model, "SENTENCE_TRANSFORMER_BACKEND", "onnx")
    monkeypatch.setattr(
        embedding_model,
        "SENTENCE_TRANSFORMER_MODEL_FILE",
        "onnx/model_qint8_avx512.onnx",
    )

    model = embedding_model.load_sentence_transformer()

    assert isinstance(model, FakeSentenceTransformer)
    assert call == {
        "model_name": "test-model",
        "backend": "onnx",
        "model_kwargs": {"file_name": "onnx/model_qint8_avx512.onnx"},
    }
