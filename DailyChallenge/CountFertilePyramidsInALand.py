class Solution:
    def countPyramids(self, grid: List[List[int]]) -> int:
        def count(g):
            dp = [row[:] for row in g]
            ans = 0
            for r in range(len(g) - 2, -1, -1):
                for c in range(1, len(g[0]) - 1):
                    if dp[r][c]:
                        dp[r][c] = 1 + min(dp[r+1][c-1], dp[r+1][c], dp[r+1][c+1])
                        ans += dp[r][c] - 1
            return ans
        return count(grid) + count(grid[::-1])
