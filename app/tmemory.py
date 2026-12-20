"""Fork: a translation database on disk (SQLite, part of Python).

Chat repeats itself ("need tank", "ty all", "lfm sm"). A line that was translated once comes back
from here at once, without asking the AI again, also after the program restarts. Only short lines
without game links are kept; the oldest unused entries go when the database is full. A translation
the player corrected by hand is kept as "fixed": it always wins and is never replaced by the AI.
"""
from __future__ import annotations

import logging
import sqlite3
import threading
import time

MAX_TEXT = 200                                       # longer lines are rarely written twice
MAX_ROWS = 50000                                     # a few MB at most
PRUNE_TO = 45000


def normalize(text: str) -> str:
    """The key of a line: spaces squeezed, letters lowered, trailing dots and marks of joy ignored."""
    plain = " ".join(text.split()).lower()
    return plain.rstrip(" .!")


class TranslationDB:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.execute("CREATE TABLE IF NOT EXISTS lines (key TEXT PRIMARY KEY, result TEXT NOT NULL, "
                         "source TEXT NOT NULL DEFAULT '', hits INTEGER NOT NULL DEFAULT 0, used REAL NOT NULL, "
                         "fixed INTEGER NOT NULL DEFAULT 0)")
        self._db.commit()
        self.hits = 0                                    # answered from here since the start

    @staticmethod
    def key(kind: str, target: str, text: str) -> str | None:
        if not text or len(text) > MAX_TEXT or "|" in text:
            return None
        plain = normalize(text)
        return f"{kind}:{target}:{plain}" if plain else None

    def get(self, kind: str, target: str, text: str) -> tuple[str, str] | None:
        key = self.key(kind, target, text)
        if key is None:
            return None
        try:
            with self._lock:
                row = self._db.execute("SELECT result, source FROM lines WHERE key = ?", (key,)).fetchone()
                if row:
                    self._db.execute("UPDATE lines SET hits = hits + 1, used = ? WHERE key = ?", (time.time(), key))
                    self._db.commit()
                    self.hits += 1
        except sqlite3.Error:
            logging.exception("translation database read")
            return None
        return (row[0], row[1]) if row else None

    def put(self, kind: str, target: str, text: str, result: str, source: str = "") -> None:
        key = self.key(kind, target, text)
        if key is None or not result or not result.strip():
            return
        try:
            with self._lock:
                self._db.execute("INSERT INTO lines (key, result, source, used) VALUES (?, ?, ?, ?) "
                                 "ON CONFLICT(key) DO UPDATE SET result = excluded.result, source = excluded.source, "
                                 "used = excluded.used WHERE fixed = 0", (key, result, source or "", time.time()))
                if self._db.execute("SELECT COUNT(*) FROM lines").fetchone()[0] > MAX_ROWS:
                    self._db.execute("DELETE FROM lines WHERE key IN (SELECT key FROM lines WHERE fixed = 0 "
                                     "ORDER BY used LIMIT ?)",
                                     (MAX_ROWS - PRUNE_TO,))
                self._db.commit()
        except sqlite3.Error:
            logging.exception("translation database write")

    def fix(self, target: str, text: str, result: str) -> bool:
        """The player's own translation of text into target: used from now on, whatever the AI says.
        Kept for every kind of request that translates text into target."""
        result = " ".join(result.split())
        keys = [self.key(kind, target, text) for kind in ("detect", "plain", "out")]
        if not result or None in keys:
            return False
        try:
            with self._lock:
                for key in keys:
                    self._db.execute("INSERT INTO lines (key, result, source, used, fixed) VALUES (?, ?, '', ?, 1) "
                                     "ON CONFLICT(key) DO UPDATE SET result = excluded.result, used = excluded.used, "
                                     "fixed = 1", (key, result, time.time()))
                self._db.commit()
        except sqlite3.Error:
            logging.exception("translation database fix")
            return False
        return True

    def fixed_count(self) -> int:
        try:
            with self._lock:
                return int(self._db.execute("SELECT COUNT(*) FROM lines WHERE fixed = 1 AND key LIKE 'detect:%'")
                           .fetchone()[0])
        except sqlite3.Error:
            return 0

    def count(self) -> int:
        try:
            with self._lock:
                return int(self._db.execute("SELECT COUNT(*) FROM lines").fetchone()[0])
        except sqlite3.Error:
            return 0

    def clear(self) -> int:
        """Forgets what the AI said; the player's own corrections stay."""
        try:
            with self._lock:
                removed = self._db.execute("DELETE FROM lines WHERE fixed = 0").rowcount
                self._db.commit()
        except sqlite3.Error:
            logging.exception("translation database clear")
            return 0
        return removed
