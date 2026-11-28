# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/examples/dfs_path_colors.py
"""mogura: 根1から各頂点までの経路にある色の種類数。

入力形式:
    N
    C_1 ... C_N
    u_1 v_1
    ...（N-1本の無向辺、1始まり）

入力例:
    4
    1 2 1 3
    1 2
    2 3
    1 4

出力例:
    1 2 2 2

全探索済みの色ではなく「現在の根からの経路上」にある色を保持する。
子から戻る時にその子の色を取り消すので、兄弟の経路へ混入しない。
"""

from mogura.dfs_patterns import mogura_dfs_events


def main():
    n = int(input())
    colors = list(map(int, input().split()))
    graph = [[] for _ in range(n)]
    for _ in range(n - 1):
        u, v = map(int, input().split())
        graph[u - 1].append(v - 1)
        graph[v - 1].append(u - 1)
    frequency = {}
    answer = [0] * n
    for entering, vertex, parent in mogura_dfs_events(graph, 0):
        color = colors[vertex]
        if entering:
            # 変更箇所: 現在の経路へ頂点の情報を追加してから答えを記録。
            frequency[color] = frequency.get(color, 0) + 1
            answer[vertex] = len(frequency)
        else:
            # 必ず対になる取消処理を書く。0になったキーは辞書から削除。
            frequency[color] -= 1
            if frequency[color] == 0:
                del frequency[color]
    print(*answer)


if __name__ == '__main__':
    main()
