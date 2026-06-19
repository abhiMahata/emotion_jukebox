import os
import threading
import webbrowser
import time
from flask import Flask, render_template
from flask_socketio import SocketIO

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from engine import MoodEngine
from camera import CameraThread

app = Flask(__name__)
app.config['SECRET_KEY'] = 'emotion_jukebox_secret!'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

engine = MoodEngine(socketio)
cameraWorker = CameraThread(engine, socketio)

@app.route('/')
def index():
    return render_template('player.html')

@socketio.on('connect')
def handleConnect():
    print('[WS] Browser player connected')
    stats = engine.getStats()
    socketio.emit('stats_update', stats)

    if engine.lastEmittedSong:
        socketio.emit('play_song', engine.lastEmittedSong)

@socketio.on('feedback')
def handleFeedback(data):
    engine.handleFeedback(data)
    stats = engine.getStats()
    socketio.emit('stats_update', stats)

@socketio.on('listen_duration')
def handleListenDuration(data):
    engine.handleListenDuration(data)

@socketio.on('song_ended')
def handleSongEnded():
    engine.forceNextSong()

if __name__ == '__main__':
    camThread = threading.Thread(target=cameraWorker.run, daemon=True)
    camThread.start()

    def openBrowser():
        time.sleep(2)
        webbrowser.open('http://localhost:5000')
    threading.Thread(target=openBrowser, daemon=True).start()

    print('[*] Starting Flask server on http://localhost:5000 ...')
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)
