# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/window.py
"""mogura: 頻度辞書を使う尺取り法。要素はhash可能であること。"""


def mogura_subarrays_distinct_leq(values, limit):
    """異なる値がlimit種類以下の非空区間の(個数, 最長長)を返す。O(n)。

    負数や文字列も可。要素の大小・和には依存しない。limit<0なら(0,0)。
    右端を1個伸ばして頻度を追加し、種類数が多すぎる間は左端を削る。
    条件を満たしたら、今の右端で終わる区間がright-left+1個増える。
    ちょうどK種類の区間数はcount_leq(K)-count_leq(K-1)で求められる。

    入力形式:
        N K
        A_1 ... A_N

    入力例:
        4 2
        1 2 1 3

    出力例:
        8 3

    読み込み・呼び出し例:
        n, k = map(int, input().split())
        a = list(map(int, input().split()))
        count, longest = mogura_subarrays_distinct_leq(a, k)
        print(count, longest)
    """
    if limit < 0:
        return 0, 0
    values = list(values)
    frequency = {}
    left = count = longest = 0
    for right, value in enumerate(values):
        frequency[value] = frequency.get(value, 0) + 1
        while len(frequency) > limit:
            old = values[left]
            frequency[old] -= 1
            if frequency[old] == 0:
                del frequency[old]
            left += 1
        length = right - left + 1
        count += length
        longest = max(longest, length)
    return count, longest


def mogura_subarrays_cover(values, required):
    """requiredの全種類を含む非空区間数を返す。O(n+len(required))。

    requiredの重複は無視する（各値を複数個要求する機能ではない）。
    requiredが空なら全非空区間を数える。values/requiredの要素はhash可能。
    左端を外しても全種類が残る間は縮める。条件を満たす最小の窓が
    [left,right]なら、開始位置0..leftのleft+1個を答えに加える。

    入力形式:
        S
        R
        （Rの各文字を1個以上含むSの連続部分文字列を数える）

    入力例:
        ABCA
        ABC

    出力例:
        3

    読み込み・呼び出し例:
        s = input().strip()
        required = input().strip()
        print(mogura_subarrays_cover(s, required))
    """
    values = list(values)
    frequency = dict.fromkeys(required, 0)
    if not frequency:
        return len(values) * (len(values) + 1) // 2
    missing = len(frequency)
    left = answer = 0
    for value in values:
        if value in frequency:
            if frequency[value] == 0:
                missing -= 1
            frequency[value] += 1
        if missing:
            continue
        while left < len(values):
            old = values[left]
            if old in frequency:
                if frequency[old] == 1:
                    break
                frequency[old] -= 1
            left += 1
        answer += left + 1
    return answer
