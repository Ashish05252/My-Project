"""
app.py — Flask backend for Fake News Detection
"""

import os
import re
import string
import pickle
import logging
from datetime import datetime

import nltk
from flask import Flask, request, jsonify, render_template

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
nltk.download("stopwords", quiet=True)
from nltk.corpus import stopwords

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

STOPWORDS = set(stopwords.words("english"))
MAX_WORDS = 2000   # safety limit

# ---------------------------------------------------------------------------
# Load model and vectorizer
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

try:
    with open(os.path.join(BASE_DIR, "model.pkl"), "rb") as f:
        model = pickle.load(f)
    with open(os.path.join(BASE_DIR, "vectorizer.pkl"), "rb") as f:
        vectorizer = pickle.load(f)
    logger.info("✅ Model and vectorizer loaded successfully.")
except FileNotFoundError as e:
    model = None
    vectorizer = None
    logger.warning(f"⚠️  Model files not found: {e}. Run train_model.py first.")


# ---------------------------------------------------------------------------
# Text preprocessing
# ---------------------------------------------------------------------------
def preprocess(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"\d+", "", text)
    text = text.translate(str.maketrans("", "", string.punctuation))
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 2]
    return " ".join(tokens)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    # -- Guard: model not loaded --
    if model is None or vectorizer is None:
        return jsonify({
            "error": "Model not loaded. Please run train_model.py first."
        }), 503

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON payload."}), 400

    text = data.get("text", "").strip()

    # -- Validation --
    if not text:
        return jsonify({"error": "Input text is empty. Please paste a news article."}), 400

    word_count = len(text.split())
    if word_count < 5:
        return jsonify({"error": "Text is too short. Please provide at least 5 words."}), 400

    if word_count > MAX_WORDS:
        return jsonify({
            "error": f"Text is too long ({word_count} words). Maximum allowed is {MAX_WORDS} words."
        }), 400

    # -- Predict --
    try:
        processed = preprocess(text)
        vectorized = vectorizer.transform([processed])
        prediction = int(model.predict(vectorized)[0])          # 0 = Fake, 1 = Real
        probabilities = model.predict_proba(vectorized)[0]      # [P(fake), P(real)]

        label = "REAL" if prediction == 1 else "FAKE"
        confidence = float(probabilities[prediction]) * 100
        fake_prob  = float(probabilities[0]) * 100
        real_prob  = float(probabilities[1]) * 100

        logger.info(f"Prediction: {label}  Confidence: {confidence:.1f}%  Words: {word_count}")

        return jsonify({
            "prediction": label,
            "confidence": round(confidence, 1),
            "fake_probability": round(fake_prob, 1),
            "real_probability": round(real_prob, 1),
            "word_count": word_count,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        })

    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return jsonify({"error": "An error occurred during prediction. Please try again."}), 500


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "model_loaded": model is not None,
        "vectorizer_loaded": vectorizer is not None,
    })


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
