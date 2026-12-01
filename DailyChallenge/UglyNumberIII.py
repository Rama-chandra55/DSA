import math

class Solution:
    def nthUglyNumber(self, n: int, a: int, b: int, c: int) -> int:
        ab, bc, ca = math.lcm(a, b), math.lcm(b, c), math.lcm(c, a)
        abc = math.lcm(ab, c)
        
        def count(k):
            return k // a + k // b + k // c - k // ab - k // bc - k // ca + k // abc
        
        lo, hi = 1, 2 * 10**9
        while lo < hi:
            mid = (lo + hi) // 2
            if count(mid) >= n:
                hi = mid
            else:
                lo = mid + 1
        return lo
