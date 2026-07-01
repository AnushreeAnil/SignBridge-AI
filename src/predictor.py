import joblib
import logging
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)


class SignPredictor:
    def __init__(self, model_path=None):
        default_path = Path(__file__).resolve().parents[1] / "models" / "sign_model.pkl"
        self.model = joblib.load(model_path or default_path)

    def predict(self, landmarks):
        if len(landmarks) != 63:
            return None, None

        feature_vector = np.array(landmarks, dtype=float).reshape(1, -1)
        prediction = self.model.predict(feature_vector)[0]
        probabilities = self.model.predict_proba(feature_vector)[0]
        class_index = int(np.where(self.model.classes_ == prediction)[0][0])
        confidence = round(float(probabilities[class_index]) * 100, 2)
        mapped_label = str(self.model.classes_[class_index])

        logger.warning(
            "INFERENCE_DEBUG class_index=%d mapped_label=%s confidence=%.2f",
            class_index,
            mapped_label,
            confidence,
        )

        return mapped_label, confidence
