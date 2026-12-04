class Solution:
    def firstMatchingCharacter(self, s: str) -> int:
        return next((i for i, c in enumerate(s) if c == s[~i]), -1)
