import os

import joblib
from flask import Flask, jsonify, request

from text_utils import clean_text

MODEL_PATH = os.path.join("models", "complaint_classifier.joblib")
MAX_TEXT_LENGTH = 5000

app = Flask(__name__)
model = joblib.load(MODEL_PATH)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Field 'text' is required and must be a non-empty string"}), 400
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({"error": f"Field 'text' must be at most {MAX_TEXT_LENGTH} characters"}), 400

    cleaned = clean_text(text)
    if not cleaned:
        return jsonify({"error": "Text has no usable words"}), 400

    probabilities = model.predict_proba([cleaned])[0]
    best = probabilities.argmax()

    return jsonify({
        "category": str(model.classes_[best]),
        "confidence": round(float(probabilities[best]), 4),
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)