"""
app.py
======
Flask-based Tagcol Sentiment Annotator.

Routes:
  GET  /                 → Upload page
  POST /annotate         → Process JSON, return annotated JSON download
  GET  /status           → JSON: ML model status
  GET  /health           → JSON: liveness check
"""

import io
import json
import logging
import os
import time
from flask import (
    Flask, request, jsonify, send_file,
    render_template, redirect, url_for,
)
from werkzeug.utils import secure_filename

from annotator.validator import validate_dataset, ValidationError
from annotator.engine import annotate
from annotator import ml_model



logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  

ALLOWED_EXTENSIONS = {"json"}



ML_LOADED = False  
logger.info("[Boot] Running lexicon + rule + morphology + emoji layers (no transformer).")



def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def process_dataset(
    dataset: list[dict],
    reannotate: bool,
) -> tuple[list[dict], dict]:
    """
    Run the annotator over the dataset.

    Args:
        dataset:    validated list of entry dicts
        reannotate: if True, re-annotate already-labeled entries too

    Returns:
        (annotated_dataset, stats_dict)
    """
    stats = {
        "total":        len(dataset),
        "processed":    0,
        "skipped":      0,
        "hard_cases":   0,
        "unlabeled":    0,
        "distribution": {"positive": 0, "negative": 0, "neutral": 0},
    }

    result = []
    for entry in dataset:
        
        new_entry = dict(entry)

        is_already_labeled = entry.get("labeled", False) and entry.get("sentiment") is not None

        if is_already_labeled and not reannotate:
            stats["skipped"] += 1
            
            s = entry.get("sentiment")
            if s in stats["distribution"]:
                stats["distribution"][s] += 1
            result.append(new_entry)
            continue

        annotation = annotate(entry)
        stats["processed"] += 1

        if annotation.hard_case:
            stats["hard_cases"] += 1

        if not annotation.labeled:
            stats["unlabeled"] += 1

        
        new_entry["sentiment"] = annotation.sentiment
        new_entry["labeled"]   = annotation.labeled

        s = annotation.sentiment
        if s in stats["distribution"]:
            stats["distribution"][s] += 1

        result.append(new_entry)

    return result, stats




@app.route("/")
def index():
    return render_template("index.html", ml_loaded=ML_LOADED, ml_model=ml_model.model_name())


@app.route("/status")
def status():
    return jsonify({
        "ml_loaded": False,
        "ml_model":  "none (lexicon+rule+morphology+emoji)",
        "layers":    ["lexicon", "morphology", "rule", "emoji"],
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/annotate", methods=["POST"])
def annotate_route():
    
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded. Use the file field 'file'."}), 400

    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not allowed_file(f.filename):
        return jsonify({"error": "Only .json files are accepted."}), 400

    
    reannotate_str = request.form.get("reannotate", "false").lower()
    reannotate = reannotate_str in ("true", "1", "yes")

    
    try:
        raw = f.read().decode("utf-8")
        data = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        return jsonify({"error": f"Invalid JSON file: {e}"}), 400

    
    try:
        dataset = validate_dataset(data)
    except ValidationError as e:
        return jsonify({"error": str(e)}), 422

    
    t0 = time.time()
    annotated, stats = process_dataset(dataset, reannotate=reannotate)
    elapsed = round(time.time() - t0, 2)
    stats["elapsed_seconds"] = elapsed

    logger.info(
        f"Annotation complete: {stats['processed']} processed, "
        f"{stats['skipped']} skipped, {stats['hard_cases']} hard cases "
        f"in {elapsed}s"
    )

    
    base = secure_filename(f.filename).replace(".json", "")
    out_filename = f"{base}_sentiment.json"

    
    out_bytes = json.dumps(annotated, ensure_ascii=False, indent=2).encode("utf-8")
    buf = io.BytesIO(out_bytes)

    
    stats_header = json.dumps(stats)

    response = send_file(
        buf,
        mimetype="application/json",
        as_attachment=True,
        download_name=out_filename,
    )
    response.headers["X-Annotation-Stats"] = stats_header
    response.headers["Access-Control-Expose-Headers"] = "X-Annotation-Stats"
    return response




if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)