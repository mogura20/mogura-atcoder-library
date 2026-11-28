# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/doubling.py
"""mogura: 各頂点の次の行き先が1つ決まるグラフのダブリング。"""


class MoguraDoubling:
    """K回移動後の頂点と、移動に伴う集約値。前処理O(n log(max_steps+1))。

    next_vertices[v]はvから1回移動した先。全頂点の行き先が0..n-1に必要。
    終点は自己ループで表現できる。max_stepsは最大問合せ回数（0も可）。
    jump(v,k)は頂点、fold(v,k)は(頂点,集約値)。各O(log(k+1))。
    values[v]は「vから出発する1回の移動で得る値」。到着頂点の値なら
    values[v]=reward[next_vertices[v]]を渡す。出発時点の値は自動加算しない。
    values省略時は移動先のみ。foldはvalues指定時だけ利用可能。
    opは結合的な演算、identityは単位元。既定は和・0。非可換でも経路順に
    集約する。値を破壊的に変更する演算は不可。領域O(n log(max_steps+1))。
    計算量はopがO(1)の場合。文字列連結等では値の大きさにも依存する。

    入力形式:
        N Q
        next_1 ... next_N
        value_1 ... value_N
        start K
        ...（Q行。頂点は1始まり。K回後の頂点と得点和）

    入力例:
        3 2
        2 3 2
        10 20 30
        1 3
        2 0

    出力例:
        2 60
        2 0

    読み込み・呼び出し例:
        n, q = map(int, input().split())
        nxt = [int(x) - 1 for x in input().split()]
        values = list(map(int, input().split()))
        queries = [tuple(map(int, input().split())) for _ in range(q)]
        db = MoguraDoubling(nxt, max((k for v, k in queries), default=0), values=values)
        for v, k in queries:
            to, total = db.fold(v - 1, k)
            print(to + 1, total)
    """

    def __init__(self, next_vertices, max_steps, *, values=None, op=None, identity=0):
        assert max_steps >= 0
        nxt = list(next_vertices)
        n = len(nxt)
        assert all(0 <= v < n for v in nxt)
        self.n, self.max_steps = n, max_steps
        self._op = op if op is not None else lambda a, b: a + b
        self._identity = identity
        self._next = [nxt]
        self._values = None
        if values is not None:
            row = list(values)
            if len(row) != n:
                raise ValueError('valuesと頂点数を一致させてください')
            self._values = [row]
        for _ in range(1, max(1, max_steps.bit_length())):
            previous = self._next[-1]
            if self._values is not None:
                row = self._values[-1]
                self._values.append([self._op(row[v], row[previous[v]]) for v in range(n)])
            self._next.append([previous[previous[v]] for v in range(n)])

    def jump(self, vertex, steps):
        """steps回移動後の頂点。0<=steps<=max_steps。O(log(steps+1))。"""
        assert 0 <= vertex < self.n and 0 <= steps <= self.max_steps
        bit = 0
        while steps:
            if steps & 1:
                vertex = self._next[bit][vertex]
            steps >>= 1
            bit += 1
        return vertex

    def fold(self, vertex, steps):
        """(移動後の頂点,経路順の集約値)。0回なら単位元。O(log(steps+1))。"""
        assert 0 <= vertex < self.n and 0 <= steps <= self.max_steps
        if self._values is None:
            raise ValueError('foldには初期化時にvaluesを指定してください')
        total, bit = self._identity, 0
        while steps:
            if steps & 1:
                total = self._op(total, self._values[bit][vertex])
                vertex = self._next[bit][vertex]
            steps >>= 1
            bit += 1
        return vertex, total
