# SignBridge AI

SignBridge AI is a polished Flask web application that brings a real-time sign language recognition experience into the browser while preserving the existing MediaPipe hand landmark pipeline and trained machine learning model.

## Overview

The project combines:

- A modern landing page and dark AI-themed UI
- A Learn Sign Language module for alphabet card practice
- A Live Recognition module that uses webcam input and the existing trained classifier
- Session-based recognition history and transcript export

## Features

- Modern responsive landing page
- Learn Sign Language alphabet cards with descriptions and practice guidance
- Live webcam recognition in the browser
- Current predicted letter and confidence score
- Word builder and sentence builder
- Clear, save word, speak, and download transcript actions
- Prediction history and dashboard stats
- SQLite-backed session logging

## Architecture

- Flask app entrypoint in app.py
- Blueprints in routes/
- ML wrapper in model/ml_service.py
- Database helpers in database.py
- Learning content in data/sign_library.json
- Templates in templates/ and styles in static/

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run the app

```bash
python main.py
```

Then open http://127.0.0.1:5000/

## Technologies

- Flask
- Python
- OpenCV
- MediaPipe
- scikit-learn
- SQLite
- HTML/CSS/JavaScript

## Screenshots

Add screenshots of the landing page, learn page, and live detection panel here.

## Future Improvements

- Add more ASL vocabulary beyond the alphabet
- Improve confidence smoothing and recognition stability
- Add gesture heatmaps and richer analytics
- Deploy the app to a cloud platform

## License

This project is provided for educational and portfolio purposes.
