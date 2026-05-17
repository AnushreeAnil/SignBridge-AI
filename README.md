# SignBridge AI

Real-Time Sign Language Recognition System

SignBridge AI is a standalone machine learning desktop application that recognizes American Sign Language alphabet gestures from a live webcam feed. It uses MediaPipe to detect hand landmarks, a trained scikit-learn model to classify signs, and OpenCV to display predictions in real time.

## Features

- Real-time webcam-based ASL alphabet recognition
- Hand landmark extraction with MediaPipe
- ML-based sign prediction using a trained scikit-learn model
- Live prediction overlay on the OpenCV camera window
- Lightweight desktop workflow with no web server required
- Simple training script for rebuilding the model from processed landmark data

## Tech Stack

- Python
- OpenCV
- MediaPipe
- scikit-learn
- pandas
- NumPy
- joblib

## Folder Structure

```text
SignBridgeAI/
├── data/
│   └── processed/
│       └── landmarks_dataset.csv
├── models/
│   └── sign_model.pkl
├── src/
│   ├── __init__.py
│   ├── camera.py
│   ├── hand_tracker.py
│   └── predictor.py
├── main.py
├── train.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone <repo_url>
cd SignBridgeAI
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
```

On Windows:

```bash
venv\Scripts\activate
```

On macOS/Linux:

```bash
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## How To Run

Start the real-time recognition app:

```bash
python main.py
```

The webcam window will open and display the predicted ASL sign on the video feed.

Press `Q` to quit.

## Training

The repository includes the processed landmark dataset and a training script. To retrain the model:

```bash
python train.py
```

The trained model is saved to:

```text
models/sign_model.pkl
```

## Screenshots

Add screenshots or demo GIFs here after recording the application in use.

```text
screenshots/
├── live_prediction.png
└── demo.gif
```

## Future Improvements

- Add support for dynamic ASL gestures and full-word recognition
- Improve prediction smoothing and confidence display
- Add model evaluation reports and confusion matrix visualization
- Package the application as an executable desktop app
- Expand training data for better lighting, hand position, and background robustness

## Resume-Worthy Description

Built a real-time Sign Language Recognition System using Python, OpenCV, MediaPipe, and scikit-learn. The application detects hand landmarks from a live webcam feed, classifies ASL alphabet gestures using a trained ML model, and overlays predictions in real time, demonstrating applied computer vision, machine learning model integration, and interactive desktop application development.
