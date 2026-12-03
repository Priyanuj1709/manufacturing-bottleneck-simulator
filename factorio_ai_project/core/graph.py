
from collections import deque, defaultdict

def build_graph(connections):
    g = defaultdict(list)
    for a,b in connections:
        g[a].append(b)
    return g

def bfs_paths(connections, start):
    g = build_graph(connections)
    q = deque([[start]])
    paths = []
    while q:
        path = q.popleft()
        node = path[-1]
        for nxt in g.get(node, []):
            newp = path + [nxt]
            q.append(newp)
            paths.append(newp)
    return paths

def dfs_longest_simple(connections, start):
    g = build_graph(connections)
    best = []
    stack = [[start]]
    while stack:
        path = stack.pop()
        node = path[-1]
        extended = False
        for nxt in g.get(node, []):
            if nxt in path:
                continue
            extended = True
            stack.append(path+[nxt])
        if not extended and len(path)>len(best):
            best = path
    return best
