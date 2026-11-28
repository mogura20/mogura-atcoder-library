# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/sweep.py
"""mogura: 半開区間のイベント走査と区間スケジューリング。"""


def mogura_distinct_cover_segments(intervals):
    """(left,right,label)の被覆ラベル種類数を区間ごとに返す。O(q log q)。

    戻り値は(left,right,種類数)のリスト。同時刻の全追加・削除をまとめて
    反映してから次の座標までの値を記録。重複する同じlabelは1種類。
    空区間は無視。入力が空なら[]。最小端点から最大端点までの間を返し、
    その範囲内の被覆0の区間も含める。隣接する同じ種類数の区間は併合。
    labelはhash可能、座標は比較可能な整数。領域O(q)。

    入力形式:
        Q
        L R X
        ...（Q行。0始まり半開区間[L,R)でラベルXが存在する）

    入力例:
        2
        0 3 7
        2 5 7

    出力例:
        0 5 1

    読み込み・呼び出し例:
        q = int(input())
        intervals = [tuple(map(int, input().split())) for _ in range(q)]
        for left, right, count in mogura_distinct_cover_segments(intervals):
            print(left, right, count)
    """
    events = {}
    for left, right, label in intervals:
        assert left <= right
        if left < right:
            events.setdefault(left, []).append((label, 1))
            events.setdefault(right, []).append((label, -1))
    coordinates = sorted(events)
    frequency, result = {}, []
    for i, left in enumerate(coordinates[:-1]):
        for label, delta in events[left]:
            frequency[label] = frequency.get(label, 0) + delta
            if frequency[label] == 0:
                del frequency[label]
        right, count = coordinates[i + 1], len(frequency)
        if result and result[-1][2] == count:
            result[-1] = (result[-1][0], right, count)
        else:
            result.append((left, right, count))
    return result


def mogura_interval_schedule(intervals):
    """重ならない半開区間を最大個数選び、採用した入力添字の列を返す。

    intervalsは(left,right)の列、left<right。端点が接する区間は両方選べる。
    終了時刻の昇順に貪欲選択。個数最大用であり、重み最大用ではない。
    O(q log q)、領域O(q)。同じ終了時刻では入力順を優先する。

    入力形式:
        N
        L_1 R_1
        ...（0始まり半開区間。最大個数のみを出力）

    入力例:
        3
        0 2
        1 4
        2 3

    出力例:
        2

    読み込み・呼び出し例:
        n = int(input())
        intervals = [tuple(map(int, input().split())) for _ in range(n)]
        print(len(mogura_interval_schedule(intervals)))
    """
    intervals = list(intervals)
    if any(left >= right for left, right in intervals):
        raise ValueError('left<rightの半開区間を指定してください')
    chosen, end = [], None
    for i in sorted(range(len(intervals)), key=lambda i: intervals[i][1]):
        left, right = intervals[i]
        if end is None or end <= left:
            chosen.append(i)
            end = right
    return chosen
