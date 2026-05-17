import joblib


class SignPredictor:
    def __init__(self):
        self.model = joblib.load("models/sign_model.pkl")

    def predict(self, landmarks):
        if len(landmarks) != 63:
            return None

        prediction = self.model.predict([landmarks])

        return prediction[0]