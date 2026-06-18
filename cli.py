import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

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

# Lock state
is_locked = False
rescan_triggered = True  # Start by scanning

# UI Button Coordinates
BTN_X, BTN_Y = 10, 10
BTN_W, BTN_H = 200, 40

def mouse_callback(event, x, y, flags, param):
    global rescan_triggered
    if event == cv2.EVENT_LBUTTONDOWN:
        if BTN_X < x < BTN_X + BTN_W and BTN_Y < y < BTN_Y + BTN_H:
            print("\n[*] On-Screen Button Clicked! Unlocking for Rescan...")
            rescan_triggered = True

def get_smoothed_mood(raw_mood):
    global mood_history
    if not raw_mood:
        return None
        
    mood_history.append(raw_mood)
    if len(mood_history) > history_size:
        mood_history.pop(0)
        
    mood_counts = {}
    for m in mood_history:
        mood_counts[m] = mood_counts.get(m, 0) + 1
        
    for m, count in mood_counts.items():
        if count / len(mood_history) >= consensus_threshold:
            return m
    return None

def main():
    global running, current_mood, is_locked, rescan_triggered, mood_history
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[!] Could not open webcam.")
        return

    print("\n" + "="*50)
    print(" 🤖 EMOTION JUKEBOX CLI 🤖 ")
    print(" Warming up camera and AI models. Please wait...")
    print("="*50 + "\n")

    # Create window and set mouse callback BEFORE the loop
    cv2.namedWindow('Emotion Jukebox - Live Analysis')
    cv2.setMouseCallback('Emotion Jukebox - Live Analysis', mouse_callback)

    while running:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.1)
            continue
            
        frame = cv2.flip(frame, 1)

        # Process vision and draw UI
        frame, raw_mood = detector.process_frame(frame)

        # Draw UI Button
        btn_color = (0, 165, 255) if not rescan_triggered else (100, 100, 100)
        cv2.rectangle(frame, (BTN_X, BTN_Y), (BTN_X + BTN_W, BTN_Y + BTN_H), btn_color, -1)
        cv2.putText(frame, "RESCAN MOOD", (BTN_X + 20, BTN_Y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Display current locked mood
        status_text = f"LOCKED: {current_mood.upper() if current_mood else 'NONE'}" if is_locked else "SCANNING..."
        cv2.putText(frame, status_text, (BTN_X, BTN_Y + BTN_H + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        if rescan_triggered:
            # Unlock the system
            is_locked = False
            rescan_triggered = False
            mood_history.clear()
            
        if not is_locked:
            smoothed_mood = get_smoothed_mood(raw_mood)
            
            if smoothed_mood and smoothed_mood != current_mood:
                current_mood = smoothed_mood
                is_locked = True # LOCK IN!
                
                print(f"\n[!] Mood locked to {current_mood.upper()}. Searching Youtube Music...")
                
                song_info = discoverer.get_song_for_mood(current_mood)
                if song_info:
                    print(f"[*] Found: {song_info['title']} by {', '.join(song_info['artists'])}")
                    print(f"[*] Opening browser player...")
                    url = f"https://music.youtube.com/watch?v={song_info['id']}&autoplay=1"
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
