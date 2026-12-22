from collections import Counter

class Solution:
    def minDeletions(self, s: str, k: int) -> int:
        counts = sorted(Counter(s).values())
        return sum(counts[:max(0, len(counts) - k)])
