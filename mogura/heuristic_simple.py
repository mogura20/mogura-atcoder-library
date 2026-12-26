# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0efe2d280cbc46a648a22e5aaef87e39408afc40/mogura/heuristic_simple.py
"""mogura: 処理順を追いやすいシンプルな焼きなまし・ビームサーチ。

評価は大きいほど良い。費用最小化なら負の費用を返す。
時間制限・重複除去などの設定が必要ならheuristic.pyの汎用版を使う。
"""

from copy import deepcopy as _mogura_simple_copy
from math import exp as _mogura_simple_exp
from random import Random as _mogura_simple_random


def mogura_anneal_simple(initial, score, neighbor, steps=10000,
                         start_temp=100.0, end_temp=0.1, seed=0):
    # ポイント: scoreとneighborを書き換える。悪化も時々受理し、探索中の最良解を返す。
    # 注意: neighborは渡されたコピーをその場で変更する（戻り値は使わない）。
    # 高速化: 毎試行のdeepcopyと全評価が重ければ、差分評価等を使う専用版へ進む。
    """固定steps回の焼きなまし。(最良状態, 最良得点)を返す。

    initialはリスト等の変更可能な状態。neighbor(state,rng)がその場で変更する。
    score(state)は状態を変えず有限の得点を返す。初期状態は変更しない。
    温度は線形に下げる。steps>=0、0<end_temp<=start_temp<∞が必要。
    時間での打切りはない。各試行は状態のコピー＋変更＋評価の費用。
    下の例は、順番を入れ替えて隣同士の差の合計を小さくする。

    入力形式:
        N K
        A_1 ... A_N
        （Kは試行回数。例では異なる整数を並べ替える）

    入力例:
        3 100
        3 1 2

    出力例:
        -2

    読み込み・呼び出し例:
        n, k = map(int, input().split())
        a = list(map(int, input().split()))
        def score(state):
            return -sum(abs(x - y) for x, y in zip(state, state[1:]))
        def neighbor(state, rng):
            if len(state) >= 2:
                i, j = rng.sample(range(len(state)), 2)
                state[i], state[j] = state[j], state[i]
        best, value = mogura_anneal_simple(a, score, neighbor, steps=k)
        print(value)
    """
    if steps < 0 or not 0 < end_temp <= start_temp < float('inf'):
        raise ValueError('steps>=0、0<end_temp<=start_temp<∞が必要です')
    rng = _mogura_simple_random(seed)
    current = _mogura_simple_copy(initial)
    current_score = score(current)
    best, best_score = _mogura_simple_copy(current), current_score
    for step in range(steps):
        candidate = _mogura_simple_copy(current)  # 1. 現在解のコピーを少し変える。
        neighbor(candidate, rng)
        value = score(candidate)
        progress = step / max(1, steps - 1)
        temperature = start_temp * (1 - progress) + end_temp * progress
        delta = value - current_score
        if delta >= 0 or rng.random() < _mogura_simple_exp(delta / temperature):
            current, current_score = candidate, value  # 2. 改善、または確率で受理。
            if value > best_score:
                best, best_score = _mogura_simple_copy(current), value  # 3. 最良解を保存。
    return best, best_score


def mogura_beam_search_simple(initial, expand, score, steps, width=100):
    # ポイント: expandとscoreを書き換える。「生成→得点順にソート→上位width個」の繰返し。
    # 注意: ちょうどsteps回進めた状態から選ぶ。親・兄弟を変更せず新しい子を返す。
    # 高速化: 分岐を減らし、評価・コピーを軽くする。重複除去が必要なら汎用版へ。
    """固定深さのビームサーチ。(最良状態, 得点)を返す。

    expand(state)は合法な次状態のiterable。score(state)は大きいほど良い。
    scoreは途中の選別と最終選択で共通。評価時に状態を変更しないこと。
    steps>=0、width>0。途中で全候補がなくなれば(None,None)。0回なら初期状態。
    重複除去・時間制限・途中完成の判定はない。最適解の保証もない。
    1段の候補C個を全保存してソート。選別O(C log(C+1))、評価は別途C回。
    下の例は、異なる整数を1個ずつ選び、隣同士の差の合計を小さくする。

    入力形式:
        N W
        A_1 ... A_N
        （Aの値はすべて異なる。Wは残す候補数）

    入力例:
        3 2
        3 1 2

    出力例:
        3 2 1
        -2

    読み込み・呼び出し例:
        n, width = map(int, input().split())
        a = list(map(int, input().split()))
        def expand(state):
            return [state + [x] for x in a if x not in state]
        def score(state):
            return -sum(abs(x - y) for x, y in zip(state, state[1:]))
        best, value = mogura_beam_search_simple([], expand, score, steps=n, width=width)
        if best is not None:
            print(*best)
            print(value)
    """
    if steps < 0 or width <= 0:
        raise ValueError('steps>=0、width>0が必要です')
    beam = [_mogura_simple_copy(initial)]
    for _ in range(steps):
        candidates = [child for state in beam for child in expand(state)]  # 1. 次候補を作る。
        if not candidates:
            return None, None
        candidates.sort(key=score, reverse=True)  # 2. 得点の高い順に並べる。
        beam = candidates[:width]  # 3. 上位だけ残す。同点なら生成順。
    return _mogura_simple_copy(beam[0]), score(beam[0])
