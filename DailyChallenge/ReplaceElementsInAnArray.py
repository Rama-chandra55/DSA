from typing import List

class Solution:
    def arrayChange(self, nums: List[int], operations: List[List[int]]) -> List[int]:
        mapping = {}
        for u, v in reversed(operations):
            mapping[u] = mapping.get(v, v)
        return [mapping.get(x, x) for x in nums]
