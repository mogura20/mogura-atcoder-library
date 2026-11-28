# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/graph_patterns.py
"""mogura: グリッドBFSと二部グラフ判定・奇閉路復元。"""

from collections import deque as _mogura_pattern_deque


def mogura_grid_bfs(grid, sources, *, blocked='#'):
    """上下左右の最短距離行列。sourcesは(row,col)の列。O(HW)、領域O(HW)。

    壁はblockedと一致するマス。到達不能は-1。全始点は距離0、重複可。
    始点が範囲外・壁ならValueError。gridは長方形で、元の行列を変更しない。
    斜め・ワープ・方向/鍵等の追加状態は扱わない。状態設計はガイドを参照。
    sources=[(r,c)]で単一始点、複数指定すれば最も近い始点からの距離。

    入力形式:
        H W
        S_1
        ...（H行。Sが始点、複数可、#が壁、.が空きマス）

    入力例:
        2 3
        S#.
        ...

    出力例:
        0 -1 4
        1 2 3

    読み込み・呼び出し例:
        h, w = map(int, input().split())
        grid = [input().strip() for _ in range(h)]
        starts = [(r, c) for r in range(h) for c in range(w) if grid[r][c] == 'S']
        for row in mogura_grid_bfs(grid, starts):
            print(*row)
    """
    height = len(grid)
    width = len(grid[0]) if height else 0
    if any(len(row) != width for row in grid):
        raise ValueError('gridは長方形です')
    distance = [[-1] * width for _ in range(height)]
    queue = _mogura_pattern_deque()
    for r, c in sources:
        if not (0 <= r < height and 0 <= c < width) or grid[r][c] == blocked:
            raise ValueError('始点は範囲内の壁でないマスです')
        if distance[r][c] == -1:
            distance[r][c] = 0
            queue.append((r, c))
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != blocked and distance[nr][nc] == -1:
                distance[nr][nc] = distance[r][c] + 1
                queue.append((nr, nc))
    return distance


def mogura_bipartite(graph):
    """無向グラフの全成分を2色に塗る。(colors, odd_cycle)を返す。O(V+E)。

    二部グラフならcolorsは0/1のリスト、odd_cycleは[]。
    二部でなければcolorsはNone、odd_cycleは奇閉路の頂点番号の列。
    閉路の末尾から先頭にも辺がある。先頭を末尾に重複させない。
    自己ループは[v]。多重辺・孤立点・空グラフにも対応。領域O(V)。
    graphは0始まりの隣接リスト、無向辺は必ず両方向へ追加する。

    入力形式:
        N M
        u_1 v_1
        ...（M本の無向辺。1始まり。判定のみ出力）

    入力例:
        3 3
        1 2
        2 3
        3 1

    出力例:
        No

    読み込み・呼び出し例:
        n, m = map(int, input().split())
        graph = [[] for _ in range(n)]
        for _ in range(m):
            u, v = map(int, input().split())
            graph[u - 1].append(v - 1)
            graph[v - 1].append(u - 1)
        colors, cycle = mogura_bipartite(graph)
        print('Yes' if colors is not None else 'No')
    """
    n = len(graph)
    colors, parent, depth = [-1] * n, [-1] * n, [0] * n
    for root in range(n):
        if colors[root] != -1:
            continue
        colors[root] = 0
        queue = _mogura_pattern_deque([root])
        while queue:
            vertex = queue.popleft()
            for to in graph[vertex]:
                if colors[to] == -1:
                    colors[to] = colors[vertex] ^ 1
                    parent[to], depth[to] = vertex, depth[vertex] + 1
                    queue.append(to)
                elif colors[to] == colors[vertex]:
                    # vertexとtoを親へ辿り、合流点までの木の道と発見辺で閉路にする。
                    a, b = vertex, to
                    left, right = [], []
                    while a != b:
                        if depth[a] >= depth[b]:
                            left.append(a)
                            a = parent[a]
                        else:
                            right.append(b)
                            b = parent[b]
                    return None, left + [a] + right[::-1]
    return colors, []
