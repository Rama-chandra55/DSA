class Solution:
    def minLights(self, lights: list[int]) -> int:
        n = len(lights)
        diff = [0] * (n + 1)

        for i, radius in enumerate(lights):
            if radius:
                left = max(0, i - radius)
                right = min(n, i + radius + 1)
                diff[left] += 1
                diff[right] -= 1

        active = gap = answer = 0
        for i in range(n):
            active += diff[i]
            if active:
                answer += (gap + 2) // 3
                gap = 0
            else:
                gap += 1

        return answer + (gap + 2) // 3
