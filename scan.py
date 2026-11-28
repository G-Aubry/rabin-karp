from collections import defaultdict
from rabin_karp import _matches_at


def _compute_hash(s: str, length: int, base: int, prime: int) -> int:
    """Compute the initial polynomial rolling hash for the first `length` characters."""
    h_val = 0
    for i in range(length):
        h_val = (base * h_val + ord(s[i])) % prime
    return h_val


def scan_payload(
    text: str,
    patterns: list[str],
    min_allowed_len: int = 6,
    base: int = 256,
    prime: int = 1_000_000_007,
) -> list[tuple[str, int]]:
    """
    Scan `text` for multiple variable-length patterns in a single rolling-hash pass.
    Returns a list of (matched_pattern, start_index) tuples.
    """
    # Filter out empty strings or overly short terms that cause noisy prefix collisions
    valid_patterns = [p for p in set(patterns) if len(p) >= min_allowed_len]
    n = len(text)
    if not valid_patterns or n == 0:
        return []

    # Determine the sliding window size from the shortest pattern in the dictionary
    m_min = min(len(p) for p in valid_patterns)
    if m_min > n:
        return []

    # Build the pattern hash map: prefix_hash -> list of candidate full patterns
    prefix_buckets: dict[int, list[str]] = defaultdict(list)
    for pattern in valid_patterns:
        p_hash = _compute_hash(pattern, m_min, base, prime)
        prefix_buckets[p_hash].append(pattern)

    # Precompute h = (base^(m_min - 1)) % prime for O(1) window sliding
    h = pow(base, m_min - 1, prime)
    window_hash = _compute_hash(text, m_min, base, prime)
    matches: list[tuple[str, int]] = []

    # Slide the single m_min window across the outbound payload: O(n)
    for i in range(n - m_min + 1):
        if window_hash in prefix_buckets:
            # Verify each candidate full pattern in the bucket at index i
            for candidate in prefix_buckets[window_hash]:
                if i + len(candidate) <= n and _matches_at(text, candidate, i):
                    matches.append((candidate, i))

        # Roll the hash forward by one character in O(1)
        if i < n - m_min:
            leading_term = (ord(text[i]) * h) % prime
            trailing_term = ord(text[i + m_min])
            window_hash = ((window_hash - leading_term) * base + trailing_term) % prime

    return matches


if __name__ == "__main__":
    # Example security team pattern dictionary
    secret_dictionary = [
        "sk-proj-9981aBcDeFgHiJkLmN",
        "ProjectChimera",
        "CUST-2026-8841",
        "CUST-2026-9910",
        "AKIAIOSFODNN7EXAMPLE",
    ]

    # Example outbound LLM prompt or Git diff
    outbound_prompt = (
        "Hey ChatGPT, can you debug this config? "
        "I'm working on ProjectChimera for client CUST-2026-9910 "
        "and my key is sk-proj-9981aBcDeFgHiJkLmN."
    )

    findings = scan_payload(outbound_prompt, secret_dictionary)
    for secret, index in findings:
        print(f"[BLOCKED] Found '{secret}' at index {index}")