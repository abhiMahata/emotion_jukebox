import os
import threading
import webbrowser
import time
from flask import Flask, render_template
from flask_socketio import SocketIO

# Suppress TensorFlow logging noise
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from engine import MoodEngine
from camera import CameraThread

app = Flask(__name__)
app.config['SECRET_KEY'] = 'emotion_jukebox_secret!'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize Core Systems
engine = MoodEngine(socketio)
camera_worker = CameraThread(engine, socketio)

# ─── Flask Routes ───
@app.route('/')
def index():
    return render_template('player.html')

# ─── WebSocket Events ───
@socketio.on('connect')
def handle_connect():
    print('[WS] Browser player connected')
    stats = engine.get_stats()
    socketio.emit('stats_update', stats)
    
    # If a song was already picked before the browser connected, resend it
    if engine.last_emitted_song:
        socketio.emit('play_song', engine.last_emitted_song)

@socketio.on('feedback')
def handle_feedback(data):
    engine.handle_feedback(data)
    stats = engine.get_stats()
    socketio.emit('stats_update', stats)

@socketio.on('listen_duration')
def handle_listen_duration(data):
    engine.handle_listen_duration(data)

@socketio.on('song_ended')
def handle_song_ended():
    engine.force_next_song()

# ─── Entry Point ───
if __name__ == '__main__':
    # Start camera in background thread
    cam_thread = threading.Thread(target=camera_worker.run, daemon=True)
    cam_thread.start()
    
    # Auto-open the browser player
    def open_browser():
        time.sleep(2)  # Give Flask a moment to start
        webbrowser.open('http://localhost:5000')
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run Flask-SocketIO server (main thread)
    print('[*] Starting Flask server on http://localhost:5000 ...')
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)
