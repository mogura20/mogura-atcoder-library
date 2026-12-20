# Source: https://github.com/mogura20/mogura-atcoder-library/blob/5d291fe4f00f51f793025086f58f7b0595e411ad/mogura/functional_graph.py
"""mogura: 関数グラフ（Functional Graph）のサイクル検出。"""

from collections import deque as _mogura_functional_deque


def mogura_functional_graph(next_vertices):
    """各頂点の行き先が1つの有向グラフを分解する。時間・領域ともにO(n)。

    next_vertices[v]は頂点vの行き先（0始まり）。入力配列は変更しない。
    戻り値は(is_cycle, cycles, distance)。
    - is_cycle[v]はvがサイクル上にあるかを表すbool。sum(is_cycle)で頂点数。
    - cyclesはサイクルごとの頂点列。最小の頂点から辺の向きに並べ、
      先頭は末尾に繰り返さない。自己ループは[v]。各列の先頭は昇順。
    - distance[v]はvから最初にサイクルに入るまでの辺数。サイクル上は0。

    入力形式:
        N
        A_1 ... A_N（行き先は1始まり）

    入力例:
        8
        2 3 4 5 6 4 8 7

    出力例:
        5
        4 5 6
        7 8
        3 2 1 0 0 0 0 0

    読み込み・呼び出し例:
        n = int(input())
        nxt = [int(x) - 1 for x in input().split()]
        is_cycle, cycles, distance = mogura_functional_graph(nxt)
        print(sum(is_cycle))
        for cycle in cycles:
            print(*(v + 1 for v in cycle))
        print(*distance)
    """
    n = len(next_vertices)
    indegree = [0] * n
    for to in next_vertices:
        assert 0 <= to < n
        indegree[to] += 1

    # 入次数0の頂点を順に取り除くと、サイクル上の頂点だけが残る。
    queue = _mogura_functional_deque(v for v in range(n) if indegree[v] == 0)
    order = []
    while queue:
        v = queue.popleft()
        order.append(v)
        to = next_vertices[v]
        indegree[to] -= 1
        if indegree[to] == 0:
            queue.append(to)
    is_cycle = [count > 0 for count in indegree]

    # 残った頂点の入次数はすべて1。列挙した頂点は0にして再訪を防ぐ。
    cycles = []
    for start in range(n):
        if indegree[start] == 0:
            continue
        cycle = []
        v = start
        while indegree[v]:
            cycle.append(v)
            indegree[v] = 0
            v = next_vertices[v]
        cycles.append(cycle)

    # 削除順を逆にたどれば、行き先の距離はすでに確定している。
    distance = [0] * n
    for v in reversed(order):
        distance[v] = distance[next_vertices[v]] + 1
    return is_cycle, cycles, distance
