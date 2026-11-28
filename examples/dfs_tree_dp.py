# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/examples/dfs_tree_dp.py
"""mogura: 隣接する2頂点を両方黒にしない、木の白黒の塗り分け数。

入力形式:
    N
    u_1 v_1
    ...（N-1本の無向辺、1始まり。結果はmod 10^9+7）

入力例:
    3
    1 2
    1 3

出力例:
    5

white[v]: vを白にしたときの、vの部分木の塗り方の数。
black[v]: vを黒にしたときの、vの部分木の塗り方の数。
DFSの帰りがけなら子のDPは完成済み。子を確定させて親へ集約する。
"""

from mogura.dfs_patterns import mogura_dfs_events


def main():
    n = int(input())
    graph = [[] for _ in range(n)]
    for _ in range(n - 1):
        u, v = map(int, input().split())
        graph[u - 1].append(v - 1)
        graph[v - 1].append(u - 1)
    mod = 10**9 + 7
    white, black = [1] * n, [1] * n  # 葉は白/黒それぞれ1通り。
    for entering, vertex, parent in mogura_dfs_events(graph, 0):
        if entering or parent == -1:
            continue
        # 変更箇所: 子の結果を親へ渡す式。数え上げなので独立な子の選択は掛ける。
        white[parent] = white[parent] * (white[vertex] + black[vertex]) % mod
        black[parent] = black[parent] * white[vertex] % mod
    print((white[0] + black[0]) % mod)


if __name__ == '__main__':
    main()
