"""
Persistent LLM Cache for CodeForge.

Thread-safe, file-backed JSON cache that survives process restarts.
Keyed by content-addressable SHA-256 hashes so identical inputs
always resolve to the same cache entry.

Usage:
    cache = PersistentCache("llm_cache.json")
    hit   = cache.get("abc123")        # returns dict | None
    cache.set("abc123", {"risk": …})   # persists immediately
    cache.clear()                      # wipes the file
"""

import json
import os
import threading
import time
from typing import Any, Dict, Optional


class PersistentCache:
    """Thread-safe, file-backed JSON dictionary."""

    # ── Construction ──────────────────────────────────────────────────
    def __init__(self, filepath: str, *, auto_save_interval: int = 0):
        """
        Parameters
        ----------
        filepath : str
            Absolute or relative path to the JSON file.
        auto_save_interval : int
            Reserved for future periodic-flush support (unused for now).
        """
        self._filepath = filepath
        self._lock = threading.Lock()
        self._dirty = False
        self._store: Dict[str, Any] = {}
        self._load()

    # ── Public API ────────────────────────────────────────────────────
    def get(self, key: str) -> Optional[Any]:
        """Return cached value for *key*, or ``None`` on miss."""
        with self._lock:
            return self._store.get(key)

    def set(self, key: str, value: Any) -> None:
        """Store *value* under *key* and persist to disk."""
        with self._lock:
            self._store[key] = value
            self._dirty = True
            self._save()

    def has(self, key: str) -> bool:
        with self._lock:
            return key in self._store

    def size(self) -> int:
        with self._lock:
            return len(self._store)

    def clear(self) -> None:
        """Wipe the entire cache (memory + disk)."""
        with self._lock:
            self._store.clear()
            self._dirty = True
            self._save()

    # ── Internals ────────────────────────────────────────────────────
    def _load(self) -> None:
        """Load the JSON file into memory.  Missing / corrupt → empty dict."""
        if not os.path.exists(self._filepath):
            self._store = {}
            return
        try:
            with open(self._filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                self._store = data
                print(f"[Cache] Loaded {len(self._store)} entries from {self._filepath}")
            else:
                print(f"[Cache] Warning: {self._filepath} is not a dict — starting fresh.")
                self._store = {}
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[Cache] Warning: Could not read {self._filepath} ({exc}) — starting fresh.")
            self._store = {}

    def _save(self) -> None:
        """Atomic-ish write: write to a temp file then rename."""
        if not self._dirty:
            return
        tmp_path = self._filepath + ".tmp"
        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(self._store, f, ensure_ascii=False)
            # On Windows, os.replace is atomic within the same volume.
            os.replace(tmp_path, self._filepath)
            self._dirty = False
        except OSError as exc:
            print(f"[Cache] Warning: Failed to persist cache ({exc}).")
