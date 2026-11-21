import urllib.request
from rabin_karp import rabin_karp


def run_verification_tests():
    # 1. Proposal Example: RNA Start Codon ("AUG")
    rna_sequence = "AUGGUGUGAGCUAUGCCUUAG"
    assert rabin_karp(rna_sequence, "AUG") == [0, 12], "Failed RNA start codon test"
    print("[PASS] RNA Start Codon test -> Indices: [0, 12]")

    # 2. Application 1: Gene Mutation Subsequence Search
    gene_seq = "ATCGTAGCTAGCTAGCATCGATCGTAGCTAGC"
    mutation_marker = "TAGCTAGC"
    assert rabin_karp(gene_seq, mutation_marker) == [4, 8, 24]
    print("[PASS] Gene sequence identification test -> Indices: [4, 8, 24]")

    # 3. Application 2: Email Spam Buzzword Detection
    email_body = "URGENT: Claim your FREE prize now! Click here for your FREE gift."
    assert rabin_karp(email_body, "FREE") == [19, 55]
    assert rabin_karp(email_body, "URGENT") == [0]
    print("[PASS] Spam buzzword detection test")

    # 4. Overlapping Patterns
    assert rabin_karp("AAAAA", "AAA") == [0, 1, 2]
    print("[PASS] Overlapping pattern test -> Indices: [0, 1, 2]")

    # 5. Edge Cases (Pattern longer than text, empty pattern, not found)
    assert rabin_karp("SHORT", "LONGER_PATTERN") == []
    assert rabin_karp("TEXT", "") == []
    assert rabin_karp("ABCDEFG", "XYZ") == []
    print("[PASS] Edge cases test")

    # 6. Forced Spurious Hash Collisions (Small prime = 13)
    # Using a tiny prime guarantees hash collisions occur, verifying _matches_at() filters them out
    noisy_text = "ABRACADABRA_ABRACADABRA"
    assert rabin_karp(noisy_text, "ABRA", prime=13) == [0, 7, 12, 19]
    print("[PASS] Spurious hash collision resistance test (prime=13)")


def test_shakespeare_chunk():
    """
    Fetches a chunk (first 50,000 characters) of the MIT Shakespeare corpus 
    and cross-validates Rabin-Karp against Python's built-in str.find().
    """
    url = "https://ocw.mit.edu/ans7870/6/6.006/s08/lecturenotes/files/t8.shakespeare.txt"
    print("\nFetching sample chunk from MIT Shakespeare corpus...")
    
    req = urllib.request.urlopen(url)
    shakespeare_chunk = req.read(50_000).decode("utf-8", errors="ignore")

    target = "Shakespeare"
    rk_indices = rabin_karp(shakespeare_chunk, target)

    # Ground-truth check using standard linear scan
    expected_indices = []
    pos = shakespeare_chunk.find(target, 0)
    while pos != -1:
        expected_indices.append(pos)
        pos = shakespeare_chunk.find(target, pos + 1)

    assert rk_indices == expected_indices
    print(f"[PASS] Shakespeare 50KB chunk test -> Found '{target}' {len(rk_indices)} times at indices {rk_indices[:5]}...")


if __name__ == "__main__":
    run_verification_tests()
    test_shakespeare_chunk()