import joblib
from pathlib import Path


class SignPredictorService:
    """Wraps the existing trained model and preserves the original prediction flow."""

    def __init__(self, model_path=None):
        default_model_path = Path(__file__).resolve().parents[1] / "models" / "sign_model.pkl"
        self.model_path = Path(model_path or default_model_path)
        self.model = joblib.load(self.model_path)

    def predict(self, landmarks):
        if len(landmarks) != 63:
            raise ValueError("Expected exactly 63 landmark values")

        features = [float(value) for value in landmarks]
        prediction = self.model.predict([features])[0]
        probabilities = self.model.predict_proba([features])[0]
        confidence = round(float(max(probabilities)) * 100, 2)
        return str(prediction), confidence


predictor_service = SignPredictorService()
