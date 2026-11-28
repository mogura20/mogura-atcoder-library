# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/ordered_multiset.py
"""mogura: 外部パッケージなしの平方分割による順序付き多重集合。"""

from bisect import bisect_left as _mogura_set_left, bisect_right as _mogura_set_right
from math import isqrt as _mogura_set_isqrt


class MoguraSortedMultiset:
    """重複ありの昇順集合。整数・タプルなど大小比較できる値に対応。

    add(x), discard(x): 1個追加/1個削除（discardは削除成功ならTrue）。
    lt/le/gt/ge(x): x未満/以下/超/以上の最寄りの値。なければNone。
    bisect_left/right(x): x未満/以下の個数。s[k]: 0始まりk番目（負添字可）。
    len(s)は総個数。count(x)は重複数。list(s)は昇順の全要素。
    setとして使う場合は「if x not in s: s.add(x)」とする。

    平方分割版: 初期化O(n log n)、通常操作は償却O(sqrt(n))、領域O(n)。
    O(log n)の平衡木ではない。全候補を事前に圧縮できる問題では、
    Fenwick Treeの頻度管理の方が速い場合がある。走査中の変更は不可。
    Noneは「要素なし」のために予約し、格納しないこと。

    入力形式:
        N Q
        A_1 ... A_N
        t x
        ...（Q行。1:追加、2:1個削除、3:x以上の最小値。なければ-1）

    入力例:
        3 4
        2 2 5
        2 2
        3 2
        1 4
        3 3

    出力例:
        2
        4

    読み込み・呼び出し例:
        n, q = map(int, input().split())
        s = MoguraSortedMultiset(map(int, input().split()))
        for _ in range(q):
            t, x = map(int, input().split())
            if t == 1:
                s.add(x)
            elif t == 2:
                s.discard(x)
            else:
                answer = s.ge(x)
                print(-1 if answer is None else answer)
    """

    def __init__(self, values=()):
        self._size = 0
        self._buckets = []
        self._rebuild(sorted(values))

    def _rebuild(self, values=None):
        if values is None:
            values = list(self)
        self._size = self._base = len(values)
        self._width = max(32, _mogura_set_isqrt(self._size) + 1)
        self._buckets = [values[i:i + self._width]
                         for i in range(0, self._size, self._width)]
        self._maxes = [bucket[-1] for bucket in self._buckets]

    def __len__(self):
        return self._size

    def __iter__(self):
        for bucket in self._buckets:
            yield from bucket

    def __contains__(self, value):
        b = _mogura_set_left(self._maxes, value)
        if b == len(self._buckets):
            return False
        bucket = self._buckets[b]
        i = _mogura_set_left(bucket, value)
        return i < len(bucket) and bucket[i] == value

    def __getitem__(self, index):
        if index < 0:
            index += self._size
        if not 0 <= index < self._size:
            raise IndexError('多重集合の添字が範囲外です')
        for bucket in self._buckets:
            if index < len(bucket):
                return bucket[index]
            index -= len(bucket)

    def add(self, value):
        """valueを1個追加。重複もそのまま保持。償却O(sqrt(n))。"""
        if not self._buckets:
            self._rebuild([value])
            return
        b = min(_mogura_set_left(self._maxes, value), len(self._buckets) - 1)
        bucket = self._buckets[b]
        bucket.insert(_mogura_set_right(bucket, value), value)
        self._size += 1
        self._maxes[b] = bucket[-1]
        if self._size > max(64, 4 * self._base):
            self._rebuild()
        elif len(bucket) > 2 * self._width:
            middle = len(bucket) // 2
            self._buckets[b:b + 1] = [bucket[:middle], bucket[middle:]]
            self._maxes[b:b + 1] = [bucket[middle - 1], bucket[-1]]

    def discard(self, value):
        """valueを1個削除。存在しなければFalse。償却O(sqrt(n))。"""
        b = _mogura_set_left(self._maxes, value)
        if b == len(self._buckets):
            return False
        bucket = self._buckets[b]
        i = _mogura_set_left(bucket, value)
        if i == len(bucket) or bucket[i] != value:
            return False
        bucket.pop(i)
        self._size -= 1
        if bucket:
            self._maxes[b] = bucket[-1]
        else:
            self._buckets.pop(b)
            self._maxes.pop(b)
        if self._size < self._base // 4:
            self._rebuild()
        return True

    def bisect_left(self, value):
        """value未満の個数。O(sqrt(n))。"""
        b = _mogura_set_left(self._maxes, value)
        total = sum(len(bucket) for bucket in self._buckets[:b])
        if b < len(self._buckets):
            total += _mogura_set_left(self._buckets[b], value)
        return total

    def bisect_right(self, value):
        """value以下の個数。O(sqrt(n))。"""
        b = _mogura_set_right(self._maxes, value)
        total = sum(len(bucket) for bucket in self._buckets[:b])
        if b < len(self._buckets):
            total += _mogura_set_right(self._buckets[b], value)
        return total

    def count(self, value):
        """valueの重複数。O(sqrt(n))。"""
        return self.bisect_right(value) - self.bisect_left(value)

    def lt(self, value):
        """value未満の最大値。なければNone。O(log n)。"""
        b = _mogura_set_left(self._maxes, value)
        if b == len(self._buckets):
            return self._maxes[-1] if b else None
        bucket = self._buckets[b]
        i = _mogura_set_left(bucket, value)
        return bucket[i - 1] if i else (self._maxes[b - 1] if b else None)

    def le(self, value):
        """value以下の最大値。なければNone。O(log n)。"""
        b = _mogura_set_right(self._maxes, value)
        if b == len(self._buckets):
            return self._maxes[-1] if b else None
        bucket = self._buckets[b]
        i = _mogura_set_right(bucket, value)
        return bucket[i - 1] if i else (self._maxes[b - 1] if b else None)

    def ge(self, value):
        """value以上の最小値。なければNone。O(log n)。"""
        b = _mogura_set_left(self._maxes, value)
        if b == len(self._buckets):
            return None
        bucket = self._buckets[b]
        return bucket[_mogura_set_left(bucket, value)]

    def gt(self, value):
        """value超の最小値。なければNone。O(log n)。"""
        b = _mogura_set_right(self._maxes, value)
        if b == len(self._buckets):
            return None
        bucket = self._buckets[b]
        return bucket[_mogura_set_right(bucket, value)]
