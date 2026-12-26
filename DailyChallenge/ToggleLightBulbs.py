class Solution:
    def toggleLightBulbs(self, bulbs: List[int]) -> List[int]:
        from collections import Counter
        c = Counter(bulbs)
        return sorted([k for k, v in c.items() if v % 2 == 1])
