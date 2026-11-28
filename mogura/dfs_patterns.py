# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/dfs_patterns.py
"""mogura: 再帰制限に依存しないDFSイベントと部分木の区間化。"""


def mogura_dfs_events(graph, sources=None):
    """(entering, vertex, parent)をDFSの進行順にyieldする。O(V+E)、領域O(V)。

    entering=Trueは頂点へ入る時、Falseは子孫の探索を終えて戻る時。
    sources=Noneは全成分、整数ならその始点、iterableなら指定した始点から。
    隣接リストの順に探索。一般グラフはvisitedで閉路・多重辺を無視した
    DFS森になる。parentはDFS木の親で、各根は-1。
    graphは0始まりの隣接リスト。走査中にgraphを変更しないこと。
    経路上の頻度はenterで加算、exitで減算する。DFS中の全体の訪問済み数
    と、現在の根からの経路上の個数を混同しない。

    入力形式:
        N
        u_1 v_1
        ...（N-1本。1始まりの無向木、根は1）

    入力例:
        3
        1 2
        1 3

    出力例:
        enter 1
        enter 2
        exit 2
        enter 3
        exit 3
        exit 1

    読み込み・呼び出し例:
        n = int(input())
        graph = [[] for _ in range(n)]
        for _ in range(n - 1):
            u, v = map(int, input().split())
            graph[u - 1].append(v - 1)
            graph[v - 1].append(u - 1)
        for entering, v, parent in mogura_dfs_events(graph, 0):
            print('enter' if entering else 'exit', v + 1)
    """
    n = len(graph)
    sources = range(n) if sources is None else ([sources] if isinstance(sources, int) else sources)
    visited = [False] * n
    for root in sources:
        assert 0 <= root < n
        if visited[root]:
            continue
        visited[root] = True
        yield True, root, -1
        stack = [(root, -1, iter(graph[root]))]
        while stack:
            vertex, parent, neighbors = stack[-1]
            to = next(neighbors, None)
            if to is None:
                stack.pop()
                yield False, vertex, parent
            elif not visited[to]:
                visited[to] = True
                yield True, to, vertex
                stack.append((to, vertex, iter(graph[to])))


def mogura_tree_euler(graph, root=0):
    """連結な無向木を部分木区間へ変換。(tin,tout,order,parent)。O(n)。

    orderは行きがけ順に各頂点を1回だけ格納。頂点vの部分木は
    order[tin[v]:tout[v]]。tin/toutは頂点番号ではなくorder内の位置。
    根の親は-1。空の木は4つの空リスト。非連結ならValueError。
    無向木であることが前提（入力の辺・向きの完全な検査はしない）。
    全辺で親へ戻る通常のEuler walkやLCA用RMQ列とは異なる。
    部分木サイズはtout[v]-tin[v]。値をorder順に並べれば部分木和を
    累積和/Fenwick Treeへ、部分木更新を遅延セグメント木へ渡せる。

    入力形式:
        N
        A_1 ... A_N
        u_1 v_1
        ...（N-1本。根1の各部分木の値の和を頂点順に出力）

    入力例:
        3
        10 20 30
        1 2
        1 3

    出力例:
        60 20 30

    読み込み・呼び出し例:
        n = int(input())
        values = list(map(int, input().split()))
        graph = [[] for _ in range(n)]
        for _ in range(n - 1):
            u, v = map(int, input().split())
            graph[u - 1].append(v - 1)
            graph[v - 1].append(u - 1)
        tin, tout, order, parent = mogura_tree_euler(graph)
        prefix = [0]
        for v in order:
            prefix.append(prefix[-1] + values[v])
        print(*(prefix[tout[v]] - prefix[tin[v]] for v in range(n)))
    """
    n = len(graph)
    if n == 0:
        return [], [], [], []
    tin, tout, parent, order = [-1] * n, [-1] * n, [-1] * n, []
    for entering, vertex, p in mogura_dfs_events(graph, root):
        if entering:
            tin[vertex] = len(order)
            order.append(vertex)
            parent[vertex] = p
        else:
            tout[vertex] = len(order)
    if len(order) != n:
        raise ValueError('連結な無向木を渡してください')
    return tin, tout, order, parent
