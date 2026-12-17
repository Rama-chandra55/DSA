class Solution:
    def longestArithmetic(self, nums: list[int]) -> int:
        n = len(nums)
        left = [2] * n
        right = [2] * n
        left[0] = right[-1] = 1

        for i in range(2, n):
            if nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2]:
                left[i] = left[i - 1] + 1

        for i in range(n - 3, -1, -1):
            if nums[i + 1] - nums[i] == nums[i + 2] - nums[i + 1]:
                right[i] = right[i + 1] + 1

        ans = max(left[n - 2], right[1]) + 1

        for i in range(1, n - 1):
            diff, rem = divmod(nums[i + 1] - nums[i - 1], 2)
            best = max(left[i - 1], right[i + 1]) + 1

            if rem == 0:
                left_run = (
                    left[i - 1]
                    if i > 1 and nums[i - 1] - nums[i - 2] == diff
                    else 1
                )
                right_run = (
                    right[i + 1]
                    if i + 2 < n and nums[i + 2] - nums[i + 1] == diff
                    else 1
                )
                best = max(best, left_run + right_run + 1)

            ans = max(ans, best)

        return ans
