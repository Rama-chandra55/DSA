from collections import defaultdict
from typing import List

class Solution:
    def smallestStringWithSwaps(self, s: str, pairs: List[List[int]]) -> str:
        parent = list(range(len(s)))
        def find(i):
            if parent[i] != i:
                parent[i] = find(parent[i])
            return parent[i]

        for u, v in pairs:
            parent[find(u)] = find(v)

        groups = defaultdict(list)
        for i, ch in enumerate(s):
            groups[find(i)].append(ch)

        for root in groups:
            groups[root].sort(reverse=True)

        return "".join(groups[find(i)].pop() for i in range(len(s)))
