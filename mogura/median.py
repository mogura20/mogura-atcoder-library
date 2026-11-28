# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/median.py
"""mogura: 2つのヒープによる追加型の中央値と絶対偏差和。"""

from heapq import heappush as _mogura_median_push, heappop as _mogura_median_pop


class MoguraMedian:
    """数値の追加と下側中央値。add O(log n)、median/absolute_sum O(1)。

    重複・負数に対応。偶数個の場合は小さい方の中央値を返し、平均は取らない。
    absolute_sum()はΣ|x-median|。値の削除は未対応。領域O(n)。
    _lowは符号を反転した最大ヒープ、_highは最小ヒープ。
    常にlen(low)==len(high)またはlen(low)==len(high)+1、lowの値<=highの値。
    空集合のmedianはValueError、absolute_sumは0。

    入力形式:
        Q
        X_1
        ...（各追加後、下側中央値と中央値からの距離の合計を出力）

    入力例:
        3
        5
        1
        9

    出力例:
        5 0
        1 4
        5 8

    読み込み・呼び出し例:
        q = int(input())
        medians = MoguraMedian()
        for _ in range(q):
            medians.add(int(input()))
            print(medians.median(), medians.absolute_sum())
    """

    def __init__(self):
        self._low, self._high = [], []
        self._low_sum = self._high_sum = 0

    def __len__(self):
        return len(self._low) + len(self._high)

    def add(self, value):
        """valueを1個追加。O(log n)。"""
        if not self._low or value <= -self._low[0]:
            _mogura_median_push(self._low, -value)
            self._low_sum += value
        else:
            _mogura_median_push(self._high, value)
            self._high_sum += value
        if len(self._low) > len(self._high) + 1:
            value = -_mogura_median_pop(self._low)
            _mogura_median_push(self._high, value)
            self._low_sum -= value
            self._high_sum += value
        elif len(self._high) > len(self._low):
            value = _mogura_median_pop(self._high)
            _mogura_median_push(self._low, -value)
            self._high_sum -= value
            self._low_sum += value

    def median(self):
        """下側中央値。空ならValueError。O(1)。"""
        if not self._low:
            raise ValueError('空集合には中央値がありません')
        return -self._low[0]

    def absolute_sum(self):
        """中央値mに対するΣ|x-m|。空なら0。O(1)。"""
        if not self._low:
            return 0
        m = self.median()
        return m * len(self._low) - self._low_sum + self._high_sum - m * len(self._high)
