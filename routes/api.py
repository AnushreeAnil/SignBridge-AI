import logging

from flask import Blueprint, current_app, jsonify, request

from database import create_session, log_prediction, get_recent_sessions
from src.predictor import SignPredictor
from utils.sign_library import SignLibrary

api_bp = Blueprint("api", __name__)
predictor = SignPredictor()
logger = logging.getLogger(__name__)


@api_bp.route("/api/session", methods=["POST"])
def create_session_api():
    return jsonify({"session_id": create_session(current_app.config["DATABASE_PATH"])})


@api_bp.route("/api/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or {}
    session_id = payload.get("session_id")
    landmarks = payload.get("landmarks")

    if landmarks is None:
        return jsonify({"error": "No landmarks supplied"}), 400

    try:
        if not isinstance(landmarks, list) or len(landmarks) != 63:
            return jsonify({"prediction": "--", "confidence": 0.0, "session_id": session_id})

        prediction, confidence = predictor.predict(landmarks)
        response_payload = {
            "prediction": prediction or "--",
            "confidence": confidence or 0.0,
            "session_id": session_id,
        }

        logger.warning(
            "PREDICT_RESPONSE predicted_class=%s confidence=%.2f response=%s",
            prediction,
            confidence or 0.0,
            response_payload,
        )

        if session_id and prediction is not None:
            log_prediction(current_app.config["DATABASE_PATH"], session_id, prediction, confidence)

        return jsonify(response_payload)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.route("/api/sessions")
def sessions_api():
    return jsonify(get_recent_sessions(current_app.config["DATABASE_PATH"], limit=10))


@api_bp.route("/api/learn/<letter>")
def learn_letter(letter):
    library = SignLibrary()
    entry = library.get_letter(letter)
    return jsonify(entry)
