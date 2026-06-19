from ytmusicapi import YTMusic
import random

class MusicDiscoverer:
    def __init__(self):
        self.ytMusic = YTMusic()

        self.moodMap = {
            'happy': ['upbeat indie pop', 'feel good acoustic', 'happy jazz', 'sunshine pop', 'afrobeat grooves'],
            'sad': ['melancholic lo-fi', 'sad piano instrumental', 'acoustic ballads', 'ambient sadcore', 'rainy day jazz'],
            'angry': ['doom metal', 'industrial rock', 'aggressive rap beats', 'punk rock energy', 'heavy bass dubstep'],
            'surprise': ['chaotic jazz', 'experimental electronic', 'glitch hop', 'psychedelic rock', 'avant-garde'],
            'fear': ['dark ambient drone', 'horror soundtrack', 'eerie classical', 'darkwave synth', 'tension film score'],
            'disgust': ['grindcore', 'noise rock', 'distorted electronic', 'harsh noise wall', 'death metal'],
            'neutral': ['ambient focus music', 'lo-fi study beats', 'chill instrumental', 'soft classical piano', 'nature sounds focus']
        }

    def getSongForMood(self, mood, preferredGenres=None):
        mood = mood.lower()
        availableGenres = self.moodMap.get(mood, self.moodMap['neutral'])

        if preferredGenres:
            validPrefs = [g for g in preferredGenres if g in availableGenres]
            if validPrefs:
                if random.random() < 0.7:
                    query = random.choice(validPrefs)
                else:
                    query = random.choice(availableGenres)
            else:
                query = random.choice(availableGenres)
        else:
            query = random.choice(availableGenres)

        try:
            searchResults = self.ytMusic.search(query, filter="songs", limit=5)
        except Exception:
            searchResults = []

        if not searchResults:
            return None

        song = random.choice(searchResults)

        return {
            'id': song.get('videoId'),
            'title': song.get('title'),
            'artists': [a.get('name') for a in song.get('artists', [])],
            'query': query
        }

if __name__ == "__main__":
    discoverer = MusicDiscoverer()
    print("Testing mood: happy")
    song = discoverer.getSongForMood('happy')
    print(f"Result: {song}")
