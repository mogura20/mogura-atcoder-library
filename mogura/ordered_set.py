# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0f36a05c7a32a709f79da3738e653dcbe254715a/mogura/ordered_set.py
"""mogura: 重複を除き、小さい順に管理する順序付き集合。"""

from mogura.ordered_multiset import MoguraSortedMultiset


class MoguraSortedSet(MoguraSortedMultiset):
    """重複なしの昇順集合。同じ値を何回追加しても1個だけ保持する。

    「値を追加・削除しながら、小さい順で管理する」平方分割版。
    座標の左右の最寄りの点、未使用の番号、異なる値のK番目などに使う。
    初期値の重複も自動で除く。元の入力は変更しない。

    add(x): 未登録なら追加してTrue、登録済みなら変更せずFalse。
    discard(x): 削除できたらTrue、なければFalse。
    lt/le/gt/ge(x): x未満/以下/超/以上の最寄りの値。なければNone。
    s[k]: 昇順で0始まりk番目。s[-1]は最大値。範囲外はIndexError。
    bisect_left/right(x): x未満/以下の要素数。重複を含まない順位になる。
    x in s: 存在判定。count(x)は0か1。len(s)は異なる値の個数。
    list(s): 昇順の全要素。走査中に集合を変更しないこと。

    初期化O(n log n)、追加・削除は償却O(√n)、順位・k番目はO(√n)。
    前後検索・存在判定・countはO(log n)、lenはO(1)、領域O(n)。
    整数・文字列・タプルなど互いに大小比較できる値に対応する。
    hashは不要なのでリストも可。格納中は値や比較順を変更しないこと。
    Noneは「要素なし」の戻り値に使うため格納しない。
    和集合・積集合の演算子、スライス、pop、key指定には対応しない。
    外部パッケージ不要。提出時はordered_multiset.pyも一緒にコピーする。
    tools/bundle.py ordered_setなら依存も自動で展開する。

    入力形式:
        N Q
        A_1 ... A_N
        t x
        ...（Q行。1:追加、2:削除、3:x以上の最小値。なければ-1）

    入力例:
        3 5
        2 2 5
        1 2
        2 2
        3 2
        1 4
        3 3

    出力例:
        5
        4

    読み込み・呼び出し例:
        n, q = map(int, input().split())
        s = MoguraSortedSet(map(int, input().split()))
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
        """初期値をソートし、同じ値を1個にまとめて構築する。"""
        unique = []
        for value in sorted(values):
            if not unique or value != unique[-1]:
                unique.append(value)
        self._rebuild(unique)

    def add(self, value):
        """未登録の値だけ追加する。追加成功ならTrue、登録済みならFalse。"""
        if value in self:
            return False
        super().add(value)
        return True

    def count(self, value):
        """存在すれば1、なければ0を返す。O(log n)。"""
        return int(value in self)
