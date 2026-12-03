from typing import List
from collections import deque

class Solution:
    def sortItems(self, n: int, m: int, group: List[int], beforeItems: List[List[int]]) -> List[int]:
        for i in range(n):
            if group[i] == -1:
                group[i] = m
                m += 1
        
        item_adj = [[] for _ in range(n)]
        item_indeg = [0] * n
        group_adj = [set() for _ in range(m)]
        group_indeg = [0] * m
        
        for u in range(n):
            ug = group[u]
            for v in beforeItems[u]:
                vg = group[v]
                item_adj[v].append(u)
                item_indeg[u] += 1
                if vg != ug and ug not in group_adj[vg]:
                    group_adj[vg].add(ug)
                    group_indeg[ug] += 1
        
        def topo(nodes, adj, indeg):
            q = deque([u for u in nodes if indeg[u] == 0])
            res = []
            while q:
                u = q.popleft()
                res.append(u)
                for v in adj[u]:
                    indeg[v] -= 1
                    if indeg[v] == 0:
                        q.append(v)
            return res if len(res) == len(nodes) else []
        
        group_order = topo(list(range(m)), group_adj, group_indeg)
        if not group_order:
            return []
        
        item_order = topo(list(range(n)), item_adj, item_indeg)
        if not item_order:
            return []
        
        group_to_items = [[] for _ in range(m)]
        for u in item_order:
            group_to_items[group[u]].append(u)
        
        ans = []
        for g in group_order:
            ans.extend(group_to_items[g])
        return ans
