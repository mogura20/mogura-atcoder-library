# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/prefix_count.py
"""mogura: 累積和を使う非空連続区間の数え上げ。負数にも対応。"""

from bisect import bisect_left as _mogura_count_bisect_left
from bisect import bisect_right as _mogura_count_bisect_right
from mogura.fenwick import MoguraFenwickTree


def mogura_count_subarrays_sum(values, target):
    """和がtargetの非空区間数を返す。辞書による期待O(n)、領域O(n)。

    S[r]-S[l]=targetをS[l]=S[r]-targetへ変形する。
    frequency={0:1}は、先頭から始まる区間のためのS[0]=0。
    必ず「数えてから登録」する。同じ位置を両端にした空区間を除くため。
    負数可。全区間の列挙・最長区間の取得は行わない。

    入力形式:
        N K
        A_1 ... A_N

    入力例:
        4 2
        1 -1 2 0

    出力例:
        4

    読み込み・呼び出し例:
        n, k = map(int, input().split())
        a = list(map(int, input().split()))
        print(mogura_count_subarrays_sum(a, k))
    """
    frequency = {0: 1}
    prefix = answer = 0
    for value in values:
        prefix += value
        answer += frequency.get(prefix - target, 0)
        frequency[prefix] = frequency.get(prefix, 0) + 1
    return answer


def mogura_count_subarrays_divisible(values, modulus):
    """和がmodulusの倍数の非空区間数。期待O(n)、領域O(min(n,modulus))。

    modulusは正の整数。負の要素も可。同じ剰余の累積和同士を組にする。

    入力形式:
        N M
        A_1 ... A_N

    入力例:
        3 3
        1 2 3

    出力例:
        3

    読み込み・呼び出し例:
        n, m = map(int, input().split())
        a = list(map(int, input().split()))
        print(mogura_count_subarrays_divisible(a, m))
    """
    if modulus <= 0:
        raise ValueError('modulusは正の整数です')
    frequency = {0: 1}
    remainder = answer = 0
    for value in values:
        remainder = (remainder + value) % modulus
        answer += frequency.get(remainder, 0)
        frequency[remainder] = frequency.get(remainder, 0) + 1
    return answer


def mogura_count_subarrays_sum_between(values, lower, upper):
    """lower<=区間和<=upperの非空区間数。O(n log n)、領域O(n)。負数可。

    値の条件は両端を含む。lower>upperなら0。
    各S[r]に対しS[r]-upper<=S[l]<=S[r]-lowerとなる既出の累積和を
    座標圧縮+Fenwick Treeで数える。和に単調性がない負数配列にも使える。

    入力形式:
        N L R
        A_1 ... A_N

    入力例:
        3 1 2
        2 -1 2

    出力例:
        4

    読み込み・呼び出し例:
        n, l, r = map(int, input().split())
        a = list(map(int, input().split()))
        print(mogura_count_subarrays_sum_between(a, l, r))
    """
    if lower > upper:
        return 0
    prefixes = [0]
    for value in values:
        prefixes.append(prefixes[-1] + value)
    ordered = sorted(set(prefixes))
    ranks = {value: i for i, value in enumerate(ordered)}
    bit = MoguraFenwickTree(len(ordered))
    answer = 0
    for prefix in prefixes:
        left = _mogura_count_bisect_left(ordered, prefix - upper)
        right = _mogura_count_bisect_right(ordered, prefix - lower)
        answer += bit.sum(left, right)
        bit.add(ranks[prefix], 1)
    return answer
