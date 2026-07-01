import os

import cv2
import numpy as np
from mediapipe.tasks.python.core.base_options import BaseOptions
from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions, RunningMode
from mediapipe.tasks.python.vision.core import image as mp_image


class HandTracker:
    def __init__(self, model_path=None):
        self.model_path = model_path or os.path.join(os.getcwd(), "hand_landmarker.task")
        self._landmarker = None
        self._initialize_landmarker()

    def _initialize_landmarker(self):
        if self._landmarker is not None:
            return

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self.model_path),
            running_mode=RunningMode.IMAGE,
        )
        self._landmarker = HandLandmarker.create_from_options(options)

    def _flatten_landmarks(self, hand_landmarks):
        if not hand_landmarks:
            return []

        flattened = []
        for landmark in hand_landmarks[:21]:
            if hasattr(landmark, "x") and hasattr(landmark, "y") and hasattr(landmark, "z"):
                x, y, z = landmark.x, landmark.y, landmark.z
            else:
                x, y, z = landmark[0], landmark[1], landmark[2] if len(landmark) > 2 else 0.0
            flattened.extend([x, y, z])

        while len(flattened) < 63:
            flattened.extend([0.0, 0.0, 0.0])

        return flattened[:63]

    def _extract_landmarks(self, frame):
        if self._landmarker is None:
            return []

        # OpenCV frames are BGR; MediaPipe's SRGB image contract requires RGB.
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image_obj = mp_image.Image(
            image_format=mp_image.ImageFormat.SRGB,
            data=np.ascontiguousarray(rgb_frame),
        )
        result = self._landmarker.detect(mp_image_obj)

        if not result.hand_landmarks:
            return []

        hand = result.hand_landmarks[0]
        return self._flatten_landmarks(hand)

    def process_frame(self, frame):
        landmarks = self._extract_landmarks(frame)
        return frame, landmarks
