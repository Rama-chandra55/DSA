from typing import List

class Solution:
    def minimumAverageDifference(self, nums: List[int]) -> int:
        n = len(nums)
        total = sum(nums)
        left = 0
        min_diff = float('inf')
        ans = 0
        
        for i, x in enumerate(nums):
            left += x
            right = total - left
            l_avg = left // (i + 1)
            r_avg = right // (n - i - 1) if i < n - 1 else 0
            diff = abs(l_avg - r_avg)
            if diff < min_diff:
                min_diff = diff
                ans = i
                
        return ans
