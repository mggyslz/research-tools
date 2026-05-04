"""
=======================
Strict validation for Tagcol JSON dataset files.

Rules:
  - Must be a non-empty list
  - Each entry must have all required fields
  - Field types must match the schema
  - Only `sentiment` and `labeled` may be modified by the pipeline
"""

from typing import Any

REQUIRED_FIELDS = {
    "id":                  (int, float),     
    "text":                str,
    "source":              str,
    "language_type":       str,
    "code_switch_density": (str, type(None)),
    "density_range":       (str, type(None)),
    "emoji_count":         (int, float),
    "has_emoji":           bool,
    "sentiment":           (str, type(None)),
    "labeled":             bool,
}

VALID_SENTIMENTS = {"positive", "negative", "neutral", None}


class ValidationError(Exception):
    pass


def validate_dataset(data: Any) -> list[dict]:
    """
    Validate the parsed JSON payload.
    Returns the dataset list on success, raises ValidationError on failure.
    """
    if not isinstance(data, list):
        raise ValidationError(
            "Dataset must be a JSON array (list). "
            f"Got: {type(data).__name__}"
        )

    if len(data) == 0:
        raise ValidationError("Dataset is empty — no entries to process.")

    errors = []
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            errors.append(f"Entry {i}: expected an object, got {type(entry).__name__}")
            continue

        
        for field, expected_type in REQUIRED_FIELDS.items():
            if field not in entry:
                errors.append(f"Entry {i} (id={entry.get('id', '?')}): missing field '{field}'")
                continue

            val = entry[field]
            if not isinstance(val, expected_type):
                
                if val is None and isinstance(expected_type, tuple) and type(None) in expected_type:
                    continue
                errors.append(
                    f"Entry {i} (id={entry.get('id', '?')}): "
                    f"field '{field}' has wrong type "
                    f"(expected {expected_type}, got {type(val).__name__})"
                )

        
        sent = entry.get("sentiment")
        if sent not in VALID_SENTIMENTS:
            errors.append(
                f"Entry {i} (id={entry.get('id', '?')}): "
                f"invalid sentiment value '{sent}' "
                f"(must be one of {VALID_SENTIMENTS})"
            )

        
        if len(errors) >= 10:
            errors.append("... (validation stopped after 10 errors)")
            break

    if errors:
        raise ValidationError("Dataset validation failed:\n" + "\n".join(f"  • {e}" for e in errors))

    return data