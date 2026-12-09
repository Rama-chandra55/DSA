import collections

class Solution:
    def matchReplacement(self, s: str, sub: str, mappings: list[list[str]]) -> bool:
        valid = collections.defaultdict(set)
        for u, v in mappings:
            valid[u].add(v)

        m, n = len(s), len(sub)
        for i in range(m - n + 1):
            for j in range(n):
                c1, c2 = sub[j], s[i + j]
                if c1 != c2 and c2 not in valid[c1]:
                    break
            else:
                return True
        return False
