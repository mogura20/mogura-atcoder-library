# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/interval_set.py
"""mogura: 整数座標の半開区間を、重なりと隣接を併合して管理する。"""

from mogura.ordered_multiset import MoguraSortedMultiset


class MoguraIntervalSet:
    """整数の半開区間[left,right)の和集合。初期状態は空。

    add/discardは新たに被覆した長さ/被覆から外れた長さを返す。
    covered_lengthは現在の被覆長。intervals()は昇順の区間一覧。
    contains(x)は点が被覆されるか。隣接区間[1,3),[3,5)も[1,5)へ併合。
    重複回数・色・重みは保持しない。discardは重複追加の回数によらず除去。
    整数座標なので被覆長は被覆された整数点の個数とも等しい。
    m=保持区間数、k=変更で削除する区間数として、add/discardは
    償却O((k+1)*sqrt(m+1))、containsはO(log(m+1))。領域O(m)。
    大量のオンライン更新では制約に応じてセグメント木等も検討する。

    入力形式:
        Q
        t L R
        ...（Q行。1:1始まり閉区間[L,R]を追加、2:除去。毎回被覆長を出力）

    入力例:
        3
        1 2 4
        1 4 6
        2 3 5

    出力例:
        3
        5
        2

    読み込み・呼び出し例:
        q = int(input())
        intervals = MoguraIntervalSet()
        for _ in range(q):
            t, l, r = map(int, input().split())
            if t == 1:
                intervals.add(l - 1, r)
            else:
                intervals.discard(l - 1, r)
            print(intervals.covered_length)
    """

    def __init__(self):
        self._ranges = MoguraSortedMultiset()
        self.covered_length = 0

    def intervals(self):
        """昇順の(left,right)一覧を新しいリストで返す。O(m)。"""
        return list(self._ranges)

    def contains(self, point):
        """pointが被覆されるか。終端は含まない。O(log(m+1))。"""
        item = self._ranges.le((point, float('inf')))
        return item is not None and point < item[1]

    def add(self, left, right):
        """[left,right)を追加。新規に被覆した長さを返す。"""
        assert left <= right
        if left == right:
            return 0
        before = self.covered_length
        item = self._ranges.le((left, float('inf')))
        if item is None or item[1] < left:
            item = self._ranges.ge((left,))
        while item is not None and item[0] <= right:
            self._ranges.discard(item)
            self.covered_length -= item[1] - item[0]
            left, right = min(left, item[0]), max(right, item[1])
            item = self._ranges.ge((left,))
        self._ranges.add((left, right))
        self.covered_length += right - left
        return self.covered_length - before

    def discard(self, left, right):
        """[left,right)を被覆から除去。除去した長さを返す。分割にも対応。"""
        assert left <= right
        if left == right:
            return 0
        before = self.covered_length
        item = self._ranges.le((left, float('inf')))
        if item is None or item[1] <= left:
            item = self._ranges.ge((left,))
        remaining = []
        while item is not None and item[0] < right:
            a, b = item
            self._ranges.discard(item)
            self.covered_length -= b - a
            if a < left:
                remaining.append((a, left))
            if right < b:
                remaining.append((right, b))
            item = self._ranges.ge((left,))
        for a, b in remaining:
            self._ranges.add((a, b))
            self.covered_length += b - a
        return before - self.covered_length
