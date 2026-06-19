# Emotion Jukebox

A real-time adaptive music engine that reads your facial expressions through your webcam and plays music that matches your mood. Built for passive, hands-free listening during study sessions.

## How It Works

1. OpenCV captures your webcam feed continuously.
2. DeepFace analyzes each frame in a background thread and classifies your expression into one of 7 emotions: happy, sad, angry, surprise, fear, disgust, or neutral.
3. A rolling window algorithm collects 60 seconds of emotion data and calculates the dominant mood. A mood shift only registers when one emotion exceeds 50% dominance over the full window and 60% dominance in the most recent 30 seconds.
4. When a shift is confirmed, the engine queries YouTube Music for a genre that matches the new mood, applies user taste preferences from past feedback, and sends the song to the browser via WebSocket.
5. The browser fades out the current track and fades in the new one without ever reloading the page.

## Tech Stack

| Component | Technology | Role |
|---|---|---|
| Vision | OpenCV | Webcam capture and frame rendering |
| Emotion ML | DeepFace (TensorFlow/Keras) | Facial expression classification |
| Backend | Flask + Flask-SocketIO | HTTP server and real-time WebSocket communication |
| Music Source | ytmusicapi + YouTube IFrame API | Song search and legal in-browser playback |
| Database | SQLite | Local taste profile persistence |
| Frontend | HTML, CSS, JavaScript | Browser player interface |
| Threading | Python `threading` | Non-blocking ML inference and concurrent camera loop |

## Project Structure

```
emotion_jukebox/
├── app.py            Entry point. Flask server and WebSocket routes.
├── engine.py         Mood stabilization algorithm and song selection logic.
├── camera.py         OpenCV webcam loop running on a background thread.
├── vision.py         DeepFace emotion inference with threaded analysis.
├── music.py          YouTube Music search with mood-to-genre mapping.
├── db.py             SQLite database for play history and feedback.
├── templates/
│   └── player.html   Browser player markup.
├── static/
│   ├── style.css     Minimal wireframe styling.
│   └── app.js        YouTube IFrame API, WebSocket client, fade engine.
├── requirements.txt
├── run.sh            Setup and launch script (Linux/Mac).
└── run.bat           Setup and launch script (Windows).
```

## Setup

Requires Python 3.10+ and a working webcam.

```bash
git clone https://github.com/yourusername/emotion-jukebox.git
cd emotion-jukebox
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Or simply run the setup script:
```bash
./run.sh       # Linux/Mac
run.bat        # Windows
```

The app opens a camera window and launches `http://localhost:5000` in your browser. Click the overlay to activate audio.

## Use Cases

- Background music for study sessions that adapts without manual intervention.
- Mood-aware ambient music for workspaces or co-working environments.
- Prototype for affective computing research and emotion-driven UI experiments.
- Demonstration of real-time ML inference with multi-threaded Python architecture.

## Key Design Decisions

**Why a rolling window instead of instant detection?**
Facial expressions flicker constantly. A 2-second frown while reading doesn't mean you're angry. The 60-second window with a 30-second recency filter ensures only genuine, sustained mood shifts trigger song changes.

**Why YouTube IFrame API instead of downloading audio?**
Downloading copyrighted audio is legally problematic. The IFrame API streams audio legally through the official YouTube player embedded in the browser.

**Why background threads for DeepFace?**
DeepFace inference takes ~1.5 seconds per frame. Running it on the main camera thread would drop the video feed to less than 1 FPS. Background threads keep the camera smooth at 30 FPS while analysis happens concurrently.

**Why SQLite for taste profiling?**
SQLite requires zero configuration and stores everything in a single local file. It persists user feedback across sessions without needing a cloud database or external service.

## Test Cases

| Test | Expected Behavior |
|---|---|
| Smile at camera for 30+ seconds | Song changes to a happy genre |
| Maintain neutral expression | Ambient/lo-fi focus music plays |
| Click thumbs up on a song | Future selections for that mood favor the same genre |
| Click thumbs down on a song | That genre is deprioritized for future plays |
| Close the OpenCV window | Application shuts down cleanly |
| Press ESC on camera window | Application shuts down cleanly |
| Open browser before camera detects mood | Browser shows "waiting for face" until first detection |
| Song ends naturally | Next song for the current mood auto-plays |
| Refresh the browser tab | Reconnects via WebSocket and resumes current song |

## Configuration

All tunable parameters are at the top of `engine.py`:

| Parameter | Default | Description |
|---|---|---|
| `windowDuration` | 60 | Seconds of mood history to retain |
| `consistencyDuration` | 30 | Seconds of recent data required for dominance check |
| `minSongPlayTime` | 90 | Minimum seconds before a song can be skipped |

Genre mappings are in `music.py` inside the `moodMap` dictionary. Each mood maps to 5 sub-genres.

## Dependencies

```
opencv-python
deepface
ytmusicapi
tf-keras
flask
flask-socketio
```

## License

MIT
