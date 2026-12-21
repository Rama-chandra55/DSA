from functools import cache

class Solution:
    def possiblyEquals(self, s1: str, s2: str) -> bool:
        def get_vals(s, i):
            v, res = 0, []
            for k in range(i, min(len(s), i + 3)):
                if not s[k].isdigit(): break
                v = v * 10 + int(s[k])
                res.append((k + 1, v))
            return res

        @cache
        def dfs(i, j, diff):
            if i == len(s1) and j == len(s2):
                return diff == 0
            if i < len(s1) and s1[i].isdigit():
                return any(dfs(ni, j, diff + v) for ni, v in get_vals(s1, i))
            if j < len(s2) and s2[j].isdigit():
                return any(dfs(i, nj, diff - v) for nj, v in get_vals(s2, j))
            if diff < 0:
                return i < len(s1) and dfs(i + 1, j, diff + 1)
            if diff > 0:
                return j < len(s2) and dfs(i, j + 1, diff - 1)
            return i < len(s1) and j < len(s2) and s1[i] == s2[j] and dfs(i + 1, j + 1, 0)

        return dfs(0, 0, 0)
