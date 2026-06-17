import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# pyrefly: ignore [missing-import]
import cv2
import time
import webbrowser
from vision import EmotionDetector
from music import MusicDiscoverer

# Globals
running = True

discoverer = MusicDiscoverer()
detector = EmotionDetector()
current_mood = None

mood_history = []
history_size = 5
consensus_threshold = 0.6

def get_smoothed_mood(raw_mood):
    global mood_history, current_mood
    if not raw_mood:
        return current_mood
        
    mood_history.append(raw_mood)
    if len(mood_history) > history_size:
        mood_history.pop(0)
        
    mood_counts = {}
    for m in mood_history:
        mood_counts[m] = mood_counts.get(m, 0) + 1
        
    for m, count in mood_counts.items():
        if count / len(mood_history) >= consensus_threshold:
            return m
    return current_mood

def main():
    global running, current_mood
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[!] Could not open webcam.")
        return

    last_music_check = 0

    print("\n" + "="*50)
    print(" 🤖 EMOTION JUKEBOX CLI 🤖 ")
    print(" Warming up camera and AI models. Please wait...")
    print("="*50 + "\n")

    while running:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.1)
            continue
            
        frame = cv2.flip(frame, 1)
        current_time = time.time()

        # Process vision and draw UI
        frame, raw_mood = detector.process_frame(frame)

        # Update Music
        if current_time - last_music_check > 0.5:
            last_music_check = current_time
            smoothed_mood = get_smoothed_mood(raw_mood)
            
            if smoothed_mood and smoothed_mood != current_mood:
                current_mood = smoothed_mood
                print(f"\n[!] Mood shifted to {current_mood.upper()}. Searching Youtube Music...")
                
                song_info = discoverer.get_song_for_mood(current_mood)
                if song_info:
                    print(f"[*] Found: {song_info['title']} by {', '.join(song_info['artists'])}")
                    print(f"[*] HIJACKING BROWSER...")
                    
                    # The Magic One-Liner
                    url = f"https://music.youtube.com/watch?v={song_info['id']}"
                    webbrowser.open(url)

        # Show Native OpenCV Window
        cv2.imshow('Emotion Jukebox - Live Analysis', frame)
        
        # Break loop if user clicks X on the window or presses ESC
        key = cv2.waitKey(30) & 0xFF
        if key == 27: # ESC
            print("\n[*] ESC pressed. Shutting down...")
            running = False
            break
            
        try:
            if cv2.getWindowProperty('Emotion Jukebox - Live Analysis', cv2.WND_PROP_VISIBLE) < 1:
                print("\n[*] Window closed. Shutting down...")
                running = False
                break
        except cv2.error:
            pass

    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
