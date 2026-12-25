class Solution:
    def flipLights(self, n: int, presses: int) -> int:
        n, p = min(n, 3), presses
        if p == 0: return 1
        if n == 1: return 2
        if n == 2: return 3 if p == 1 else 4
        return 4 if p == 1 else (7 if p == 2 else 8)
