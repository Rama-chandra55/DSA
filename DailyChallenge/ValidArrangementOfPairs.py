from collections import defaultdict, deque
from typing import List

class Solution:
    def validArrangement(self, pairs: List[List[int]]) -> List[List[int]]:
        graph = defaultdict(deque)
        in_degree = defaultdict(int)
        out_degree = defaultdict(int)
        
        for u, v in pairs:
            graph[u].append(v)
            out_degree[u] += 1
            in_degree[v] += 1
            
        start_node = pairs[0][0]
        for node in out_degree:
            if out_degree[node] - in_degree[node] == 1:
                start_node = node
                break
                
        res = []
        stack = [start_node]
        
        while stack:
            curr = stack[-1]
            if graph[curr]:
                nxt = graph[curr].popleft()
                stack.append(nxt)
            else:
                res.append(stack.pop())
                
        res.reverse()
        return [[res[i], res[i+1]] for i in range(len(res) - 1)]
