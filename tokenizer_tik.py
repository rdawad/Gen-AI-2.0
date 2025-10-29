# ──────────────────────────────────────────────────────────────────────
#  TOKEN‑BUCKET (sliding 60‑second window) – protects you from TPM errors
# ──────────────────────────────────────────────────────────────────────
import time
from collections import deque
import tiktoken
import streamlit as st

TOKENIZER = tiktoken.get_encoding("cl100k_base")   # same as Groq OSS models
TPM_LIMIT = 8_000                                 # free/on‑demand tier

class TokenBucket:
    """Simple sliding‑window bucket that tracks token usage per minute."""
    def __init__(self, limit: int = TPM_LIMIT):
        self.limit = limit
        self.history = deque()               # (timestamp, token_count)

    def _purge(self):
        now = time.time()
        while self.history and now - self.history[0][0] > 60:
            self.history.popleft()

    def used(self) -> int:
        self._purge()
        return sum(cnt for _, cnt in self.history)

    def can_consume(self, n: int) -> bool:
        return self.used() + n <= self.limit

    def wait_for_capacity(self, n: int):
        """Block until enough tokens are free."""
        while not self.can_consume(n):
            # time until the oldest entry expires
            oldest_ts = self.history[0][0]
            sleep_sec = max(0.0, 60 - (time.time() - oldest_ts)) + 0.1
            st.warning(f"⏳ Waiting {sleep_sec:.1f}s for TPM quota …")
            time.sleep(sleep_sec)

    def consume(self, n: int):
        self.history.append((time.time(), n))
# ──────────────────────────────────────────────────────────────────────

def tokens_for_request(messages: list[dict], max_output: int) -> int:
    """
    Returns: prompt tokens + max_output (the amount Groq reserves for the call).
    """
    total = 0
    for m in messages:
        total += len(TOKENIZER.encode(m.get("content", "")))
    total += max_output
    return total