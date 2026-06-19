import sqlite3
import os
from datetime import datetime

dbPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jukebox.db')

class TasteDatabase:
    def __init__(self):
        self.conn = sqlite3.connect(dbPath, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._createTables()

    def _createTables(self):
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS play_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                mood TEXT NOT NULL,
                genre_query TEXT NOT NULL,
                song_id TEXT NOT NULL,
                song_title TEXT NOT NULL,
                listen_duration REAL DEFAULT 0,
                rating INTEGER DEFAULT 0
            )
        ''')
        self.conn.commit()

    def logPlay(self, mood, genreQuery, songId, songTitle):
        self.conn.execute(
            'INSERT INTO play_history (timestamp, mood, genre_query, song_id, song_title) VALUES (?, ?, ?, ?, ?)',
            (datetime.now().isoformat(), mood, genreQuery, songId, songTitle)
        )
        self.conn.commit()
        return self.conn.execute('SELECT last_insert_rowid()').fetchone()[0]

    def updateFeedback(self, rowId, rating=None, listenDuration=None):
        if rating is not None:
            self.conn.execute(
                'UPDATE play_history SET rating = ? WHERE id = ?',
                (rating, rowId)
            )
        if listenDuration is not None:
            self.conn.execute(
                'UPDATE play_history SET listen_duration = ? WHERE id = ?',
                (listenDuration, rowId)
            )
        self.conn.commit()

    def getPreferredGenres(self, mood):
        rows = self.conn.execute('''
            SELECT genre_query,
                   AVG(rating) as avg_rating,
                   AVG(listen_duration) as avg_duration,
                   COUNT(*) as play_count
            FROM play_history
            WHERE mood = ? AND (rating != 0 OR listen_duration > 30)
            GROUP BY genre_query
            ORDER BY avg_rating DESC, avg_duration DESC
        ''', (mood,)).fetchall()

        if not rows:
            return []

        return [row['genre_query'] for row in rows if row['avg_rating'] >= 0]

    def getStats(self):
        total = self.conn.execute('SELECT COUNT(*) FROM play_history').fetchone()[0]
        liked = self.conn.execute('SELECT COUNT(*) FROM play_history WHERE rating = 1').fetchone()[0]
        disliked = self.conn.execute('SELECT COUNT(*) FROM play_history WHERE rating = -1').fetchone()[0]

        moodCounts = {}
        rows = self.conn.execute('SELECT mood, COUNT(*) as cnt FROM play_history GROUP BY mood').fetchall()
        for row in rows:
            moodCounts[row['mood']] = row['cnt']

        return {
            'total_plays': total,
            'liked': liked,
            'disliked': disliked,
            'mood_breakdown': moodCounts
        }

    def close(self):
        self.conn.close()
