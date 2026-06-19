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
        """
        Runs the OpenCV + DeepFace loop in a background thread.
        Pushes mood readings into the rolling window and triggers song changes.
        """
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print('[!] Could not open webcam. Exiting camera thread.')
            return
        
        print('\n' + '=' * 55)
        print('  🤖  EMOTION JUKEBOX v2  —  Adaptive Music Engine')
        print('  Camera is live. Open http://localhost:5000 in your browser.')
        print('=' * 55 + '\n')
        
        cv2.namedWindow('Emotion Jukebox — Vision')
        last_mood_emit = 0
        
        while self.running:
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue
            
            frame = cv2.flip(frame, 1)
            frame, raw_mood = self.detector.process_frame(frame)
            
            # Feed raw mood into the engine's rolling window
            if raw_mood:
                self.engine.push_mood(raw_mood)
                
                # Periodically emit mood to browser for the orb visualization
                now = time.time()
                if now - last_mood_emit > 2.0:
                    last_mood_emit = now
                    self.socketio.emit('mood_update', {'mood': raw_mood})
            
            # Check if we should change the song
            self.engine.process_and_play()
            
            # Draw status text on the OpenCV window
            h, w = frame.shape[:2]
            overlay_text = f'MOOD: {raw_mood.upper() if raw_mood else "DETECTING..."}' 
            cv2.putText(frame, overlay_text, (10, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            if self.engine.current_mood:
                playing_text = f'PLAYING FOR: {self.engine.current_mood.upper()}'
                cv2.putText(frame, playing_text, (10, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 0), 1)
            
            cv2.imshow('Emotion Jukebox — Vision', frame)
            
            key = cv2.waitKey(30) & 0xFF
            if key == 27:  # ESC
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
        os._exit(0)  # Force exit since Flask is running in main thread
