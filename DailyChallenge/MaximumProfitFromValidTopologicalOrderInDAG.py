class Solution:
    def maxProfit(self, n: int, edges: list[list[int]], score: list[int]) -> int:
        pred = [0] * n
        for u, v in edges:
            pred[v] |= 1 << u
        dp = [-1] * (1 << n)
        dp[0] = 0
        for mask in range(1 << n):
            cur = dp[mask]
            if cur < 0:
                continue
            k = mask.bit_count() + 1
            rem = ((1 << n) - 1) ^ mask
            while rem:
                b = rem & -rem
                v = b.bit_length() - 1
                rem ^= b
                if (pred[v] & mask) == pred[v]:
                    nxt = mask | b
                    if cur + score[v] * k > dp[nxt]:
                        dp[nxt] = cur + score[v] * k
        return dp[-1]
