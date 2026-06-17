from ytmusicapi import YTMusic
import random

class MusicDiscoverer:
    def __init__(self):
        self.ytmusic = YTMusic()
        
        # Hyper-specific mood to search query mapping
        self.mood_map = {
            'happy': 'upbeat indie pop',
            'sad': 'melancholic lo-fi',
            'angry': 'doom metal',
            'surprise': 'chaotic jazz',
            'fear': 'dark ambient drone',
            'disgust': 'grindcore',
            'neutral': 'ambient focus music'
        }

    def get_song_for_mood(self, mood):
        """
        Takes an emotion string (like 'happy' or 'sad') and returns a song ID from YouTube Music.
        """
        mood = mood.lower()
        query = self.mood_map.get(mood, self.mood_map['neutral'])
        
        # Search YT Music for songs matching the query
        search_results = self.ytmusic.search(query, filter="songs", limit=5)
        
        if not search_results:
            return None
            
        # We pick randomly from the top 5 to keep the playlist slightly fresh
        song = random.choice(search_results)
        
        return {
            'id': song.get('videoId'),
            'title': song.get('title'),
            'artists': [a.get('name') for a in song.get('artists', [])],
            'query': query
        }

if __name__ == "__main__":
    discoverer = MusicDiscoverer()
    print("Testing mood: happy")
    song = discoverer.get_song_for_mood('happy')
    print(f"Result: {song}")
