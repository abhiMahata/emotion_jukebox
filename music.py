from ytmusicapi import YTMusic
import random

class MusicDiscoverer:
    def __init__(self):
        self.ytmusic = YTMusic()
        
        # Multiple genre options per mood for variety and personalization
        self.mood_map = {
            'happy': ['upbeat indie pop', 'feel good acoustic', 'happy jazz', 'sunshine pop', 'afrobeat grooves'],
            'sad': ['melancholic lo-fi', 'sad piano instrumental', 'acoustic ballads', 'ambient sadcore', 'rainy day jazz'],
            'angry': ['doom metal', 'industrial rock', 'aggressive rap beats', 'punk rock energy', 'heavy bass dubstep'],
            'surprise': ['chaotic jazz', 'experimental electronic', 'glitch hop', 'psychedelic rock', 'avant-garde'],
            'fear': ['dark ambient drone', 'horror soundtrack', 'eerie classical', 'darkwave synth', 'tension film score'],
            'disgust': ['grindcore', 'noise rock', 'distorted electronic', 'harsh noise wall', 'death metal'],
            'neutral': ['ambient focus music', 'lo-fi study beats', 'chill instrumental', 'soft classical piano', 'nature sounds focus']
        }

    def get_song_for_mood(self, mood, preferred_genres=None):
        """
        Takes an emotion string and returns a song dict from YouTube Music.
        If preferred_genres is provided (from taste profile), those are weighted higher.
        """
        mood = mood.lower()
        available_genres = self.mood_map.get(mood, self.mood_map['neutral'])
        
        # If the user has preferred genres for this mood, weight them heavily
        if preferred_genres:
            # Filter to only valid genres that exist in our map
            valid_prefs = [g for g in preferred_genres if g in available_genres]
            if valid_prefs:
                # 70% chance of picking a preferred genre, 30% chance of exploring
                if random.random() < 0.7:
                    query = random.choice(valid_prefs)
                else:
                    query = random.choice(available_genres)
            else:
                query = random.choice(available_genres)
        else:
            query = random.choice(available_genres)
        
        # Search YT Music for songs matching the query
        try:
            search_results = self.ytmusic.search(query, filter="songs", limit=5)
        except Exception:
            search_results = []
        
        if not search_results:
            return None
            
        # Pick randomly from top 5 to keep the playlist fresh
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

