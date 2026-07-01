import cv2
from collections import Counter
from src.hand_tracker import HandTracker
from src.predictor import SignPredictor


def run_camera():
    tracker = HandTracker()
    predictor = SignPredictor()

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Cannot access webcam")
        return

    prediction_history = []
    stable_prediction = ""

    while True:
        success, frame = cap.read()

        if not success:
            break

        frame, landmarks = tracker.process_frame(frame)

        if landmarks:
            prediction, _ = predictor.predict(landmarks)

            if prediction:
                prediction_history.append(prediction)

                if len(prediction_history) > 15:
                    prediction_history.pop(0)

                stable_prediction = Counter(prediction_history).most_common(1)[0][0]

        if stable_prediction:
            cv2.putText(
                frame,
                f"Predicted: {stable_prediction}",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        cv2.imshow("SignBridge AI", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
