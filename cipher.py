"""
PxCipher - Cipher Module
Core Caesar Cipher encryption and decryption logic.
Designed to be easily extended with additional cipher algorithms.
"""

import time
from typing import Protocol, Tuple


class CipherAlgorithm(Protocol):
    """Protocol for pluggable cipher algorithms (future-ready)."""

    def encrypt(self, text: str, key: int) -> str: ...
    def decrypt(self, text: str, key: int) -> str: ...
    def name(self) -> str: ...


class CaesarCipher:
    """
    Caesar Cipher implementation.

    Rules:
      - Uppercase letters rotate within A-Z
      - Lowercase letters rotate within a-z
      - Digits, symbols, and whitespace are preserved unchanged
    """

    ALPHABET_SIZE = 26

    def name(self) -> str:
        return "Caesar Cipher"

    def encrypt(self, text: str, key: int) -> Tuple[str, float]:
        """
        Encrypt plaintext using a Caesar shift.

        Args:
            text: The plaintext string.
            key:  The shift amount (any integer; normalised to 0-25).

        Returns:
            (ciphertext, elapsed_ms)
        """
        t0 = time.perf_counter()
        shift = key % self.ALPHABET_SIZE
        result = self._shift(text, shift)
        elapsed = (time.perf_counter() - t0) * 1000
        return result, elapsed

    def decrypt(self, text: str, key: int) -> Tuple[str, float]:
        """
        Decrypt ciphertext using a Caesar shift.

        Args:
            text: The ciphertext string.
            key:  The original shift amount.

        Returns:
            (plaintext, elapsed_ms)
        """
        t0 = time.perf_counter()
        shift = key % self.ALPHABET_SIZE
        result = self._shift(text, -shift)
        elapsed = (time.perf_counter() - t0) * 1000
        return result, elapsed

    def _shift(self, text: str, shift: int) -> str:
        """Apply a character shift, preserving case and non-alpha chars."""
        chars = []
        for ch in text:
            if ch.isupper():
                shifted = chr((ord(ch) - ord('A') + shift) % self.ALPHABET_SIZE + ord('A'))
                chars.append(shifted)
            elif ch.islower():
                shifted = chr((ord(ch) - ord('a') + shift) % self.ALPHABET_SIZE + ord('a'))
                chars.append(shifted)
            else:
                chars.append(ch)
        return "".join(chars)


# Registry for future cipher algorithms — add new ciphers here
CIPHER_REGISTRY: dict[str, CipherAlgorithm] = {
    "caesar": CaesarCipher(),
    # Future: "vigenere": VigenereCipher(),
    # Future: "rot13": ROT13Cipher(),
    # Future: "affine": AffineCipher(),
    # Future: "playfair": PlayfairCipher(),
    # Future: "aes": AESCipher(),
}

DEFAULT_CIPHER = "caesar"


def get_cipher(name: str = DEFAULT_CIPHER) -> CipherAlgorithm:
    """Retrieve a cipher instance by name."""
    return CIPHER_REGISTRY.get(name, CIPHER_REGISTRY[DEFAULT_CIPHER])
