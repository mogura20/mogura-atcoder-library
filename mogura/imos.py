# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/imos.py
"""mogura: オフラインの区間・長方形加算。すべて0始まり・半開区間。"""


class MoguraImos:
    """区間加算を蓄積し、最後に配列へ復元する。add O(1)、build O(n)。

    更新途中の区間和を問い合わせる用途はFenwick/遅延セグメント木を使う。
    buildは差分配列を変更しない。再度buildしても、追加更新してもよい。
    負の加算・空区間に対応。入力の閉区間[L,R]はadd(L-1,R,x)へ変換。

    入力形式:
        N Q
        L_1 R_1 X_1
        ...
        L_Q R_Q X_Q
        （1始まり閉区間にXを加算する）

    入力例:
        5 2
        1 3 2
        3 5 -1

    出力例:
        2 2 1 -1 -1

    読み込み・呼び出し例:
        n, q = map(int, input().split())
        imos = MoguraImos(n)
        for _ in range(q):
            l, r, x = map(int, input().split())
            imos.add(l - 1, r, x)
        print(*imos.build())
    """

    def __init__(self, n):
        assert n >= 0
        self.n = n
        self._diff = [0] * (n + 1)

    def add(self, left, right, value=1):
        """[left,right)にvalueを加算する。O(1)。"""
        assert 0 <= left <= right <= self.n
        self._diff[left] += value
        self._diff[right] -= value

    def build(self):
        """各位置の最終値を新しいリストで返す。O(n)、元の差分は保持。"""
        result, total = [], 0
        for i in range(self.n):
            total += self._diff[i]
            result.append(total)
        return result


class MoguraImos2D:
    """長方形加算。add O(1)、build O(HW)、領域O(HW)。

    add(top,left,bottom,right,value)の長方形は上下・左右とも半開区間。
    buildは何回でも呼べ、結果は毎回新しい行列。オンライン問合せは不可。
    座標が10^9など大きい場合は先に座標圧縮する。圧縮後の1マスの
    面積は1とは限らず、(元の行座標の差)*(元の列座標の差)を掛ける。

    入力形式:
        H W Q
        r1 c1 r2 c2 X
        ...（Q行、1始まり・両端を含む長方形へXを加算）

    入力例:
        2 3 2
        1 1 2 2 1
        2 2 2 3 4

    出力例:
        1 1 0
        1 5 4

    読み込み・呼び出し例:
        h, w, q = map(int, input().split())
        imos = MoguraImos2D(h, w)
        for _ in range(q):
            r1, c1, r2, c2, x = map(int, input().split())
            imos.add(r1 - 1, c1 - 1, r2, c2, x)
        for row in imos.build():
            print(*row)
    """

    def __init__(self, height, width):
        assert height >= 0 and width >= 0
        self.height, self.width = height, width
        self._diff = [[0] * (width + 1) for _ in range(height + 1)]

    def add(self, top, left, bottom, right, value=1):
        """[top,bottom)×[left,right)へvalueを加える。O(1)。"""
        assert 0 <= top <= bottom <= self.height
        assert 0 <= left <= right <= self.width
        d = self._diff
        d[top][left] += value
        d[top][right] -= value
        d[bottom][left] -= value
        d[bottom][right] += value

    def build(self):
        """最終行列を返す。O(HW)。差分を保持するためコピー上で復元する。"""
        result = [row[:self.width] for row in self._diff[:self.height]]
        for r, row in enumerate(result):
            total = 0
            for c in range(self.width):
                total += row[c]
                row[c] = total + (result[r - 1][c] if r else 0)
        return result
