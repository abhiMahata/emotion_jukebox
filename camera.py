import cv2
import time
import os
from vision import EmotionDetector

class CameraThread:
    def __init__(self, engine, socketio):
        self.engine = engine
        self.socketio = socketio
        self.detector = EmotionDetector()
        self.running = True

    def run(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print('[!] Could not open webcam. Exiting camera thread.')
            return

        print('\n' + '=' * 55)
        print('  🤖  EMOTION JUKEBOX v2  —  Adaptive Music Engine')
        print('  Camera is live. Open http://localhost:5000 in your browser.')
        print('=' * 55 + '\n')

        cv2.namedWindow('Emotion Jukebox — Vision')
        lastMoodEmit = 0

        while self.running:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue

            frame = cv2.flip(frame, 1)
            frame, rawMood = self.detector.processFrame(frame)

            if rawMood:
                self.engine.pushMood(rawMood)

                now = time.time()
                if now - lastMoodEmit > 2.0:
                    lastMoodEmit = now
                    self.socketio.emit('mood_update', {'mood': rawMood})

            self.engine.processAndPlay()

            h, w = frame.shape[:2]
            overlayText = f'MOOD: {rawMood.upper() if rawMood else "DETECTING..."}'
            cv2.putText(frame, overlayText, (10, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            if self.engine.currentMood:
                playingText = f'PLAYING FOR: {self.engine.currentMood.upper()}'
                cv2.putText(frame, playingText, (10, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 0), 1)

            cv2.imshow('Emotion Jukebox — Vision', frame)

            key = cv2.waitKey(30) & 0xFF
            if key == 27:
                print('\n[*] ESC pressed. Shutting down...')
                break

            try:
                if cv2.getWindowProperty('Emotion Jukebox — Vision', cv2.WND_PROP_VISIBLE) < 1:
                    print('\n[*] Window closed. Shutting down...')
                    break
            except cv2.error:
                pass

        cap.release()
        cv2.destroyAllWindows()
        self.engine.close()
        os._exit(0)
