class Solution:
    def canMakeSubsequence(self, s: str, t: str) -> bool:
        n, m = len(s), len(t)
        if n > m:
            return False
        L = [-1] * n
        j = 0
        for i, c in enumerate(s):
            while j < m and t[j] != c:
                j += 1
            if j == m:
                break
            L[i] = j
            j += 1
        R = [m] * n
        j = m - 1
        for i in range(n - 1, -1, -1):
            while j >= 0 and t[j] != s[i]:
                j -= 1
            if j < 0:
                break
            R[i] = j
            j -= 1
        for i in range(n):
            if L[i] != -1 and R[i] != m:
                return True
        for i in range(n):
            p = L[i - 1] if i > 0 else -1
            nx = R[i + 1] if i + 1 < n else m
            if p < nx - 1:
                return True
        return False
