"""
PxCipher - Brute Force Module
Attempts all possible Caesar Cipher shifts and returns candidates.
"""

import time
from typing import List, Tuple
from cipher import CaesarCipher


BruteResult = Tuple[int, str]


class BruteForce:
    """Brute-force all 25 possible Caesar shift keys."""

    def __init__(self) -> None:
        self._cipher = CaesarCipher()

    def run(self, ciphertext: str) -> Tuple[List[BruteResult], float]:
        """
        Try every shift key from 1 to 25.

        Args:
            ciphertext: The encrypted text to analyse.

        Returns:
            (results, elapsed_ms) where results is a list of (key, plaintext).
        """
        t0 = time.perf_counter()
        results: List[BruteResult] = []
        for key in range(1, 26):
            plaintext, _ = self._cipher.decrypt(ciphertext, key)
            results.append((key, plaintext))
        elapsed = (time.perf_counter() - t0) * 1000
        return results, elapsed

    def score_results(self, results: List[BruteResult]) -> List[Tuple[int, str, float]]:
        """
        Heuristically score each brute-force result by English letter frequency.
        Returns list of (key, plaintext, score) sorted descending by score.
        """
        common = set("etaoinshrdlcumwfgypbvkjxqzETAOINSHRDLCUMWFGYPBVKJXQZ")
        scored = []
        for key, text in results:
            score = sum(1 for ch in text if ch in common) / max(len(text), 1)
            scored.append((key, text, score))
        return sorted(scored, key=lambda x: x[2], reverse=True)
