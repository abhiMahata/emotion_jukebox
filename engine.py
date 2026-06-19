import time
from collections import deque
from music import MusicDiscoverer
from db import TasteDatabase

windowDuration = 60
consistencyDuration = 30
minSongPlayTime = 90

class MoodEngine:
    def __init__(self, socketio):
        self.socketio = socketio
        self.tasteDb = TasteDatabase()
        self.discoverer = MusicDiscoverer()
        self.moodWindow = deque(maxlen=40)

        self.currentMood = None
        self.currentRowId = None
        self.lastSongTime = 0
        self.lastEmittedSong = None

    def pushMood(self, mood):
        self.moodWindow.append((time.time(), mood))

    def getDominantMood(self):
        now = time.time()

        while self.moodWindow and (now - self.moodWindow[0][0]) > windowDuration:
            self.moodWindow.popleft()

        if not self.moodWindow:
            return None

        moodCounts = {}
        for ts, mood in self.moodWindow:
            moodCounts[mood] = moodCounts.get(mood, 0) + 1

        dominant = max(moodCounts, key=moodCounts.get)
        dominantRatio = moodCounts[dominant] / len(self.moodWindow)

        if dominantRatio < 0.5:
            return None

        recentCutoff = now - consistencyDuration
        recentMoods = [m for ts, m in self.moodWindow if ts >= recentCutoff]

        if not recentMoods:
            return None

        recentDominantCount = sum(1 for m in recentMoods if m == dominant)
        recentRatio = recentDominantCount / len(recentMoods)

        if recentRatio >= 0.6:
            return dominant

        return None

    def processAndPlay(self):
        dominant = self.getDominantMood()
        if dominant:
            timeSinceLast = time.time() - self.lastSongTime

            if dominant != self.currentMood or (self.lastSongTime == 0):
                if timeSinceLast >= minSongPlayTime or self.lastSongTime == 0:
                    print(f'\n[!] Mood shift detected: {self.currentMood} → {dominant.upper()}')
                    self.currentMood = dominant
                    self.pickAndPlay(dominant)

    def pickAndPlay(self, mood):
        preferred = self.tasteDb.getPreferredGenres(mood)

        songInfo = self.discoverer.getSongForMood(mood, preferredGenres=preferred if preferred else None)
        if not songInfo:
            print(f'[!] No song found for mood: {mood}')
            return

        self.currentRowId = self.tasteDb.logPlay(
            mood=mood,
            genreQuery=songInfo['query'],
            songId=songInfo['id'],
            songTitle=songInfo['title']
        )
        self.lastSongTime = time.time()

        artistsStr = ', '.join(songInfo['artists']) if songInfo['artists'] else 'Unknown Artist'

        print(f'[♫] Now playing: {songInfo["title"]} by {artistsStr}')
        print(f'    Genre: {songInfo["query"]} | Mood: {mood.upper()}')

        songPayload = {
            'video_id': songInfo['id'],
            'title': songInfo['title'],
            'artists': artistsStr,
            'genre': songInfo['query'],
            'mood': mood,
            'row_id': self.currentRowId
        }
        self.lastEmittedSong = songPayload

        self.socketio.emit('play_song', songPayload)

    def forceNextSong(self):
        print('[WS] Song ended naturally, picking next song...')
        self.lastSongTime = 0
        if self.currentMood:
            self.pickAndPlay(self.currentMood)

    def handleFeedback(self, data):
        rowId = data.get('row_id')
        rating = data.get('rating', 0)
        duration = data.get('duration', 0)
        if rowId:
            self.tasteDb.updateFeedback(rowId, rating=rating, listenDuration=duration)
            print(f'[DB] Feedback: row={rowId}, rating={rating}, duration={duration:.0f}s')

    def handleListenDuration(self, data):
        rowId = data.get('row_id')
        duration = data.get('duration', 0)
        if rowId:
            self.tasteDb.updateFeedback(rowId, listenDuration=duration)

    def getStats(self):
        return self.tasteDb.getStats()

    def close(self):
        self.tasteDb.close()
