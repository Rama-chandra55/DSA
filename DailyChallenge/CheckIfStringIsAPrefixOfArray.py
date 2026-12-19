class Solution:
    def isPrefixString(self, s: str, words: List[str]) -> bool:
        curr = ""
        for w in words:
            curr += w
            if curr == s:
                return True
            if len(curr) > len(s):
                break
        return False
