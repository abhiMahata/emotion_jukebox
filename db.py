import sqlite3
import os
import time
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jukebox.db')

class TasteProfile:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
    
    def _create_tables(self):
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
    
    def log_play(self, mood, genre_query, song_id, song_title):
        """Record a new song play event. Returns the row ID."""
        self.conn.execute(
            'INSERT INTO play_history (timestamp, mood, genre_query, song_id, song_title) VALUES (?, ?, ?, ?, ?)',
            (datetime.now().isoformat(), mood, genre_query, song_id, song_title)
        )
        self.conn.commit()
        return self.conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    
    def update_feedback(self, row_id, rating=None, listen_duration=None):
        """Update feedback for a specific play event."""
        if rating is not None:
            self.conn.execute(
                'UPDATE play_history SET rating = ? WHERE id = ?',
                (rating, row_id)
            )
        if listen_duration is not None:
            self.conn.execute(
                'UPDATE play_history SET listen_duration = ? WHERE id = ?',
                (listen_duration, row_id)
            )
        self.conn.commit()
    
    def get_preferred_genres(self, mood):
        """
        Returns a list of genre queries for a given mood, ordered by preference.
        Preference is calculated from average rating + normalized listen duration.
        Returns empty list if no history exists for this mood.
        """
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
    
    def get_stats(self):
        """Return summary statistics for the UI."""
        total = self.conn.execute('SELECT COUNT(*) FROM play_history').fetchone()[0]
        liked = self.conn.execute('SELECT COUNT(*) FROM play_history WHERE rating = 1').fetchone()[0]
        disliked = self.conn.execute('SELECT COUNT(*) FROM play_history WHERE rating = -1').fetchone()[0]
        
        mood_counts = {}
        rows = self.conn.execute('SELECT mood, COUNT(*) as cnt FROM play_history GROUP BY mood').fetchall()
        for row in rows:
            mood_counts[row['mood']] = row['cnt']
        
        return {
            'total_plays': total,
            'liked': liked,
            'disliked': disliked,
            'mood_breakdown': mood_counts
        }
    
    def close(self):
        self.conn.close()
