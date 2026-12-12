import heapq
from typing import List

class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        a, b = heapq.nlargest(2, (abs(x) for x in nums))
        return a * b * 100000
