from typing import List

class Solution:
    def subArrayRanges(self, nums: List[int]) -> int:
        def get_sum(is_max: bool) -> int:
            st = []
            res = 0
            n = len(nums)
            for i in range(n + 1):
                while st and (i == n or (nums[st[-1]] >= nums[i] if is_max else nums[st[-1]] <= nums[i])):
                    j = st.pop()
                    k = st[-1] if st else -1
                    res += nums[j] * (j - k) * (i - j)
                st.append(i)
            return res
        return get_sum(False) - get_sum(True)
