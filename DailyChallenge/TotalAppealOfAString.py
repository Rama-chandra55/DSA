class Solution:
    def appealSum(self, s: str) -> int:
        res = cur = 0
        last = {}
        for i, c in enumerate(s):
            cur += i - last.get(c, -1)
            last[c] = i
            res += cur
        return res
