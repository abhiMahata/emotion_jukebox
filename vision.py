import cv2
import time
import threading
from deepface import DeepFace

class EmotionDetector:
    def __init__(self):
        self.cached_emotion = None
        self.cached_region = None
        self.is_analyzing = False
        self.last_analyze_time = 0

    def analyze_frame_bg(self, frame):
        try:
            result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False, silent=True)
            if isinstance(result, list):
                result = result[0]
                
            if 'face_confidence' in result and result['face_confidence'] < 0.5:
                 self.cached_emotion = None
                 self.cached_region = None
            else:
                 self.cached_emotion = result.get('dominant_emotion')
                 self.cached_region = result.get('region')
        except Exception:
            pass
        finally:
            self.is_analyzing = False

    def process_frame(self, frame):
        """
        Runs async analysis and draws bounding boxes on the frame.
        Returns the annotated frame, the latest detected emotion.
        """
        current_time = time.time()
        
        # Dispatch DeepFace analysis every 1.5s so we don't freeze the video
        if current_time - self.last_analyze_time > 1.5 and not self.is_analyzing:
            self.is_analyzing = True
            self.last_analyze_time = current_time
            t_analyze = threading.Thread(target=self.analyze_frame_bg, args=(frame.copy(),), daemon=True)
            t_analyze.start()

        # Draw cached bounding box data (capture to locals to avoid thread race)
        emotion = self.cached_emotion
        region = self.cached_region
        if region and emotion:
            x, y, w_box, h_box = region['x'], region['y'], region['w'], region['h']
            x, y = max(0, x), max(0, y)
            
            color = (0, 255, 0)
            cv2.rectangle(frame, (x, y), (x+w_box, y+h_box), color, 2)
            
            text = f" {emotion.upper()} "
                 
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            thickness = 2
            (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, thickness)
            cv2.rectangle(frame, (x, y - text_h - 10), (x + text_w, y), color, -1)
            cv2.putText(frame, text, (x, y - 5), font, font_scale, (0, 0, 0), thickness)
            
        return frame, emotion
