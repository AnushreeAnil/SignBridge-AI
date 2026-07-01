import sqlite3
import unittest

import numpy as np

from app import app, init_db
from src.predictor import SignPredictor


class SignBridgeAppTests(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_home_page_renders(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'SignBridge AI', response.data)

    def test_about_page_renders(self):
        response = self.app.get('/about')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'About', response.data)

    def test_learn_page_renders(self):
        response = self.app.get('/learn')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Learn Sign Language', response.data)

    def test_predict_endpoint_requires_landmarks(self):
        response = self.app.post('/api/predict', json={'session_id': 'abc'})
        self.assertEqual(response.status_code, 400)

    def test_predict_endpoint_returns_model_prediction_and_confidence(self):
        features = [0.01 * (index % 7) for index in range(63)]
        expected_prediction, expected_confidence = SignPredictor().predict(features)

        response = self.app.post('/api/predict', json={'landmarks': features})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["prediction"], expected_prediction)
        self.assertEqual(response.get_json()["confidence"], expected_confidence)

    def test_predictor_matches_direct_desktop_model_inference(self):
        features = [0.01 * (index % 7) for index in range(63)]
        predictor = SignPredictor()
        expected_label = str(predictor.model.predict([features])[0])
        expected_confidence = round(
            float(np.max(predictor.model.predict_proba([features])[0])) * 100,
            2,
        )

        self.assertEqual(predictor.predict(features), (expected_label, expected_confidence))

    def test_database_initialization(self):
        init_db()
        conn = sqlite3.connect('signbridge.db')
        try:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
            self.assertTrue(cursor.fetchone())
        finally:
            conn.close()


if __name__ == '__main__':
    unittest.main()
