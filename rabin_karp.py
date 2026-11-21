def _matches_at(text: str, pattern: str, start_index: int) -> bool:
    """Verify character-by-character match to guard against hash collisions."""
    m = len(pattern)
    for j in range(m):
        if text[start_index + j] != pattern[j]:
            return False
    return True

def rabin_karp(text: str, pattern: str, base: int = 256, prime: int = 1_000_000_007) -> list[int]:
    """
    Find all starting indices of `pattern` in `text` using the Rabin-Karp algorithm.
    base = 256 used for ASCII values 
    1_000_000_007 chosen for prime because less odds of collision, around one in a billion
    """
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []
    matches = []
    # Precompute h = (base^(m-1)) % prime for removing the leading character
    h = pow(base, m - 1, prime)
    pattern_hash = 0
    window_hash = 0
    # Calculate initial hash values for pattern and first window of text: O(m)
    for i in range(m):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % prime
        window_hash = (base * window_hash + ord(text[i])) % prime
    # Slide the window across the text: O(n)
    for i in range(n - m + 1):
        # Check if hashes match and verify characters to prevent false positives
        if pattern_hash == window_hash and _matches_at(text, pattern, i):
            matches.append(i)
        # Compute hash for the next window in O(1)
        if i < n - m:
            leading_term = (ord(text[i]) * h) % prime
            trailing_term = ord(text[i + m])
            window_hash = ((window_hash - leading_term) * base + trailing_term) % prime
    return matches