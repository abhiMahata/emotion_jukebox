import time
from collections import deque
from music import MusicDiscoverer
from db import TasteDatabase

# ─── Settings ───
WINDOW_DURATION = 60         # Keep mood history for 60 seconds
CONSISTENCY_DURATION = 30    # A mood must be dominant for last 30s to trigger change
MIN_SONG_PLAY_TIME = 90      # Minimum seconds a song must play before switching

class MoodEngine:
    def __init__(self, socketio):
        self.socketio = socketio
        self.taste_db = TasteDatabase()
        self.discoverer = MusicDiscoverer()
        self.mood_window = deque(maxlen=40) # Assume roughly 1 reading per 1.5s
        
        self.current_mood = None
        self.current_row_id = None
        self.last_song_time = 0
        self.last_emitted_song = None

    def push_mood(self, mood):
        self.mood_window.append((time.time(), mood))

    def get_dominant_mood(self):
        """
        Analyze the rolling mood window and determine if there's a consistent 
        dominant mood that has been present for CONSISTENCY_DURATION seconds.
        """
        now = time.time()
        
        # Prune stale entries
        while self.mood_window and (now - self.mood_window[0][0]) > WINDOW_DURATION:
            self.mood_window.popleft()
        
        if not self.mood_window:
            return None
        
        # Count occurrences of each mood
        mood_counts = {}
        for ts, mood in self.mood_window:
            mood_counts[mood] = mood_counts.get(mood, 0) + 1
        
        # Find the most frequent mood
        dominant = max(mood_counts, key=mood_counts.get)
        dominant_ratio = mood_counts[dominant] / len(self.mood_window)
        
        # Must be >50% of readings
        if dominant_ratio < 0.5:
            return None
        
        # Check if this mood has been consistently present for CONSISTENCY_DURATION
        recent_cutoff = now - CONSISTENCY_DURATION
        recent_moods = [m for ts, m in self.mood_window if ts >= recent_cutoff]
        
        if not recent_moods:
            return None
        
        recent_dominant_count = sum(1 for m in recent_moods if m == dominant)
        recent_ratio = recent_dominant_count / len(recent_moods)
        
        if recent_ratio >= 0.6:
            return dominant
        
        return None

    def process_and_play(self):
        """Check dominant mood and trigger song pick if conditions met."""
        dominant = self.get_dominant_mood()
        if dominant:
            time_since_last = time.time() - self.last_song_time
            
            if dominant != self.current_mood or (self.last_song_time == 0):
                # New mood detected or first song
                if time_since_last >= MIN_SONG_PLAY_TIME or self.last_song_time == 0:
                    print(f'\n[!] Mood shift detected: {self.current_mood} → {dominant.upper()}')
                    self.current_mood = dominant
                    self.pick_and_play(dominant)

    def pick_and_play(self, mood):
        """Search for a song matching the mood and emit play event to browser."""
        preferred = self.taste_db.get_preferred_genres(mood)
        
        song_info = self.discoverer.get_song_for_mood(mood, preferred_genres=preferred if preferred else None)
        if not song_info:
            print(f'[!] No song found for mood: {mood}')
            return
        
        # Log to database
        self.current_row_id = self.taste_db.log_play(
            mood=mood,
            genre_query=song_info['query'],
            song_id=song_info['id'],
            song_title=song_info['title']
        )
        self.last_song_time = time.time()
        
        artists_str = ', '.join(song_info['artists']) if song_info['artists'] else 'Unknown Artist'
        
        print(f'[♫] Now playing: {song_info["title"]} by {artists_str}')
        print(f'    Genre: {song_info["query"]} | Mood: {mood.upper()}')
        
        # Build payload and store it for late-connecting browsers
        song_payload = {
            'video_id': song_info['id'],
            'title': song_info['title'],
            'artists': artists_str,
            'genre': song_info['query'],
            'mood': mood,
            'row_id': self.current_row_id
        }
        self.last_emitted_song = song_payload
        
        # Emit to all connected browser clients
        self.socketio.emit('play_song', song_payload)

    def force_next_song(self):
        """When a song ends naturally, force a new pick for the current mood."""
        print('[WS] Song ended naturally, picking next song...')
        self.last_song_time = 0
        if self.current_mood:
            self.pick_and_play(self.current_mood)

    def handle_feedback(self, data):
        row_id = data.get('row_id')
        rating = data.get('rating', 0)
        duration = data.get('duration', 0)
        if row_id:
            self.taste_db.update_feedback(row_id, rating=rating, listen_duration=duration)
            print(f'[DB] Feedback: row={row_id}, rating={rating}, duration={duration:.0f}s')

    def handle_listen_duration(self, data):
        row_id = data.get('row_id')
        duration = data.get('duration', 0)
        if row_id:
            self.taste_db.update_feedback(row_id, listen_duration=duration)

    def get_stats(self):
        return self.taste_db.get_stats()

    def close(self):
        self.taste_db.close()
