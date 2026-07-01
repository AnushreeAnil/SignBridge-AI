import unittest
from unittest.mock import Mock, patch

import numpy as np

from src.hand_tracker import HandTracker


class HandTrackerTests(unittest.TestCase):
    def test_flatten_landmarks_produces_63_feature_values(self):
        tracker = HandTracker()
        sample_landmarks = [
            [0.1, 0.2, -0.01],
            [0.3, 0.4, -0.02],
            [0.5, 0.6, -0.03],
        ]

        features = tracker._flatten_landmarks(sample_landmarks)

        self.assertEqual(len(features), 63)
        self.assertEqual(features[0], 0.1)
        self.assertEqual(features[2], -0.01)
        self.assertEqual(features[-1], 0.0)

    def test_extract_landmarks_converts_opencv_bgr_frame_to_rgb(self):
        tracker = HandTracker()
        tracker._landmarker = Mock()
        tracker._landmarker.detect.return_value = Mock(hand_landmarks=[])
        frame = np.array([[[1, 2, 3]]], dtype=np.uint8)

        with patch("src.hand_tracker.mp_image.Image") as image_class:
            tracker._extract_landmarks(frame)

        np.testing.assert_array_equal(
            image_class.call_args.kwargs["data"],
            np.array([[[3, 2, 1]]], dtype=np.uint8),
        )


if __name__ == '__main__':
    unittest.main()
