from typing import List
from collections import deque

class Solution:
    def minimumCost(self, nums: List[int], cost: List[int], k: int) -> int:
        n = len(nums)
        P = [0] * (n + 1)
        C = [0] * (n + 1)
        for idx in range(n):
            P[idx + 1] = P[idx] + nums[idx]
            C[idx + 1] = C[idx] + cost[idx]

        dp = [float('inf')] * (n + 1)
        dp[0] = 0
        ans = float('inf')

        for i in range(1, n + 1):
            next_dp = [float('inf')] * (n + 1)
            dq = deque()

            def intersect(l1, l2):
                m1, b1 = l1
                m2, b2 = l2
                return (b2 - b1) / (m1 - m2)

            for r in range(1, n + 1):
                l = r - 1
                if dp[l] < float('inf'):
                    m, b = -C[l], dp[l]
                    new_line = (m, b)
                    while len(dq) >= 2 and intersect(dq[-1], new_line) <= intersect(dq[-2], dq[-1]):
                        dq.pop()
                    dq.append(new_line)

                if dq:
                    x = P[r] + k * i
                    while len(dq) >= 2 and dq[1][0] * x + dq[1][1] <= dq[0][0] * x + dq[0][1]:
                        dq.popleft()
                    next_dp[r] = (dq[0][0] * x + dq[0][1]) + x * C[r]

            dp = next_dp
            ans = min(ans, dp[n])

        return ans
