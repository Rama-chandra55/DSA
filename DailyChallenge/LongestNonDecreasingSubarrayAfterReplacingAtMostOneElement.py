class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        n = len(nums)
        if n <= 2:
            return n
        L, R = [1] * n, [1] * n
        for i in range(1, n):
            if nums[i] >= nums[i - 1]:
                L[i] += L[i - 1]
        for i in range(n - 2, -1, -1):
            if nums[i] <= nums[i + 1]:
                R[i] += R[i + 1]
        ans = max(L[-2] + 1, R[1] + 1)
        for i in range(1, n - 1):
            ans = max(ans, L[i - 1] + 1, R[i + 1] + 1)
            if nums[i - 1] <= nums[i + 1]:
                ans = max(ans, L[i - 1] + 1 + R[i + 1])
        return ans
