import cv2
import time
import threading
from deepface import DeepFace

class EmotionDetector:
    def __init__(self):
        self.cachedEmotion = None
        self.cachedRegion = None
        self.isAnalyzing = False
        self.lastAnalyzeTime = 0

    def analyzeFrameBg(self, frame):
        try:
            result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False, silent=True)
            if isinstance(result, list):
                result = result[0]

            if 'face_confidence' in result and result['face_confidence'] < 0.5:
                self.cachedEmotion = None
                self.cachedRegion = None
            else:
                self.cachedEmotion = result.get('dominant_emotion')
                self.cachedRegion = result.get('region')
        except Exception:
            pass
        finally:
            self.isAnalyzing = False

    def processFrame(self, frame):
        currentTime = time.time()

        if currentTime - self.lastAnalyzeTime > 1.5 and not self.isAnalyzing:
            self.isAnalyzing = True
            self.lastAnalyzeTime = currentTime
            analysisThread = threading.Thread(target=self.analyzeFrameBg, args=(frame.copy(),), daemon=True)
            analysisThread.start()

        emotion = self.cachedEmotion
        region = self.cachedRegion
        if region and emotion:
            x, y, wBox, hBox = region['x'], region['y'], region['w'], region['h']
            x, y = max(0, x), max(0, y)

            color = (0, 255, 0)
            cv2.rectangle(frame, (x, y), (x+wBox, y+hBox), color, 2)

            text = f" {emotion.upper()} "

            font = cv2.FONT_HERSHEY_SIMPLEX
            fontScale = 0.7
            thickness = 2
            (textW, textH), _ = cv2.getTextSize(text, font, fontScale, thickness)
            cv2.rectangle(frame, (x, y - textH - 10), (x + textW, y), color, -1)
            cv2.putText(frame, text, (x, y - 5), font, fontScale, (0, 0, 0), thickness)

        return frame, emotion
