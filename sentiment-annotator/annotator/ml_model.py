"""
=====================
Stub — transformer ML layer has been removed.

This module is kept as a no-op shim so that app.py and any external code
that imports from annotator.ml_model continues to work without modification.

All calls return the "not loaded" / None path, which the engine handles
gracefully by relying entirely on the lexicon + rule + emoji layers.
"""


def load_model(model_name=None) -> bool:
    return False


def is_loaded() -> bool:
    return False


def model_name() -> str:
    return "none (lexicon+rule+emoji only)"


def predict(text: str):
    return None