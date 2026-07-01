const video = document.getElementById('video');
const overlay = document.getElementById('overlay');
const loadingOverlay = document.getElementById('loading-overlay');
const cameraStatus = document.getElementById('camera-status');
const currentLetter = document.getElementById('current-letter');
const confidence = document.getElementById('confidence');
const wordBuilder = document.getElementById('word-builder');
const sentenceBuilder = document.getElementById('sentence-builder');
const historyList = document.getElementById('prediction-history');
const toggleCameraButton = document.getElementById('toggle-camera');
const clearTranscriptButton = document.getElementById('clear-transcript');
const saveWordButton = document.getElementById('save-word');
const speakSentenceButton = document.getElementById('speak-sentence');
const downloadTranscriptButton = document.getElementById('download-transcript');

const CONFIDENCE_THRESHOLD = 70;
const STABLE_FRAME_COUNT = 7;
const PREDICTION_INTERVAL_MS = 150;

const state = {
  streamActive: false,
  sessionId,
  sentence: '',
  word: '',
  history: [],
  lastSentAt: 0,
  requestInFlight: false,
  candidatePrediction: null,
  candidateFrameCount: 0,
  acceptedPrediction: null,
};

function setStatus(text, ok = true) {
  cameraStatus.textContent = text;
  cameraStatus.style.background = ok ? 'rgba(52,211,153,0.16)' : 'rgba(248,113,113,0.16)';
  cameraStatus.style.color = ok ? '#34d399' : '#f87171';
}

function updateHistory() {
  historyList.innerHTML = '';
  state.history.slice(-8).reverse().forEach((item) => {
    const li = document.createElement('li');
    li.textContent = `${item.label} · ${item.confidence}%`;
    historyList.appendChild(li);
  });
}

function flattenLandmarks(landmarks) {
  return landmarks.flatMap((landmark) => [landmark.x, landmark.y, landmark.z]);
}

function drawLandmarks(results) {
  const context = overlay.getContext('2d');
  const width = overlay.width || video.videoWidth || 640;
  const height = overlay.height || video.videoHeight || 480;
  overlay.width = width;
  overlay.height = height;
  context.clearRect(0, 0, width, height);
  if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
    context.save();
    context.scale(-1, 1);
    context.translate(-width, 0);
    window.drawConnectors(context, results.multiHandLandmarks[0], window.HAND_CONNECTIONS, { color: '#38bdf8', lineWidth: 2 });
    window.drawLandmarks(context, results.multiHandLandmarks[0], { color: '#ffffff', lineWidth: 1, radius: 3 });
    context.restore();
  }
}

function updateTranscript(prediction, confidenceValue) {
  if (!prediction || prediction === '--' || prediction === ' ' || prediction === '') {
    currentLetter.textContent = '--';
    confidence.textContent = '0%';
    state.candidatePrediction = null;
    state.candidateFrameCount = 0;
    return;
  }

  const numericConfidence = Number(confidenceValue) || 0;
  currentLetter.textContent = prediction;
  confidence.textContent = `${numericConfidence}%`;

  if (numericConfidence < CONFIDENCE_THRESHOLD) {
    confidence.textContent = `${numericConfidence}% · Low Confidence`;
    state.candidatePrediction = null;
    state.candidateFrameCount = 0;
    return;
  }

  if (state.candidatePrediction === prediction) {
    state.candidateFrameCount += 1;
  } else {
    state.candidatePrediction = prediction;
    state.candidateFrameCount = 1;
  }

  const isStable = state.candidateFrameCount >= STABLE_FRAME_COUNT;
  if (isStable && state.acceptedPrediction !== prediction) {
    state.acceptedPrediction = prediction;
    state.history.push({ label: prediction, confidence: numericConfidence });
    updateHistory();
    if (prediction.toLowerCase() === 'del') {
      state.word = state.word.slice(0, -1);
    } else {
      state.word += prediction;
    }
    wordBuilder.textContent = state.word || '--';
  }
}

async function predictFromLandmarks(landmarks) {
  if (!state.streamActive || state.requestInFlight) return;

  state.requestInFlight = true;
  try {
    const response = await fetch('/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ landmarks, session_id: state.sessionId }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Prediction request failed');
    }
    console.debug('Prediction response', {
      prediction: data.prediction,
      confidence: data.confidence,
    });
    updateTranscript(data.prediction, data.confidence);
  } catch (error) {
    console.error(error);
  } finally {
    state.requestInFlight = false;
  }
}

async function initializeHands() {
  if (!window.Hands || !window.Camera) {
    throw new Error('MediaPipe Hands failed to load');
  }

  const hands = new window.Hands({
    locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`,
  });

  hands.setOptions({
    // Match the original Python mp.solutions.hands.Hands configuration.
    selfieMode: false,
    maxNumHands: 1,
    modelComplexity: 1,
    minDetectionConfidence: 0.7,
    minTrackingConfidence: 0.7,
  });

  hands.onResults((results) => {
    drawLandmarks(results);
    const now = Date.now();
    if (state.streamActive && !state.requestInFlight && now - state.lastSentAt >= PREDICTION_INTERVAL_MS) {
      state.lastSentAt = now;
      if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
        predictFromLandmarks(flattenLandmarks(results.multiHandLandmarks[0]));
      } else {
        updateTranscript('--', 0);
      }
    }
  });

  const camera = new window.Camera(video, {
    onFrame: async () => {
      await hands.send({ image: video });
    },
    width: 640,
    height: 480,
  });

  await camera.start();
}

async function startCamera() {
  try {
    loadingOverlay.hidden = false;
    const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    video.srcObject = stream;
    await video.play();
    state.streamActive = true;
    await initializeHands();
    loadingOverlay.hidden = true;
    setStatus('Camera live');
    toggleCameraButton.textContent = 'Stop Camera';
  } catch (error) {
    state.streamActive = false;
    if (video.srcObject) {
      video.srcObject.getTracks().forEach((track) => track.stop());
      video.srcObject = null;
    }
    loadingOverlay.hidden = true;
    setStatus('Recognition unavailable', false);
    console.error(error);
  }
}

function stopCamera() {
  if (video.srcObject) {
    video.srcObject.getTracks().forEach((track) => track.stop());
  }
  state.streamActive = false;
  setStatus('Camera stopped', false);
  toggleCameraButton.textContent = 'Start Camera';
  loadingOverlay.hidden = false;
  loadingOverlay.textContent = 'Camera paused';
}

toggleCameraButton.addEventListener('click', () => {
  if (state.streamActive) {
    stopCamera();
  } else {
    startCamera();
  }
});

clearTranscriptButton.addEventListener('click', () => {
  state.sentence = '';
  state.word = '';
  state.history = [];
  state.candidatePrediction = null;
  state.candidateFrameCount = 0;
  state.acceptedPrediction = null;
  updateHistory();
  wordBuilder.textContent = '--';
  sentenceBuilder.textContent = '--';
  currentLetter.textContent = '--';
  confidence.textContent = '0%';
});

saveWordButton.addEventListener('click', () => {
  if (!state.word) return;
  state.sentence = `${state.sentence}${state.word} `;
  sentenceBuilder.textContent = state.sentence;
  state.word = '';
  wordBuilder.textContent = '--';
});

speakSentenceButton.addEventListener('click', () => {
  if (!state.sentence) return;
  if ('speechSynthesis' in window) {
    const utterance = new SpeechSynthesisUtterance(state.sentence);
    utterance.lang = 'en-US';
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  }
});

downloadTranscriptButton.addEventListener('click', () => {
  if (!state.sentence) return;
  const blob = new Blob([state.sentence], { type: 'text/plain;charset=utf-8' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = 'signbridge-transcript.txt';
  link.click();
});
