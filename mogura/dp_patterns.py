# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/mogura/dp_patterns.py
"""mogura: 問題の設定を差し替えて使うDP。状態設計はdocs/dp_dfs.mdを参照。"""


def mogura_knapsack01(items, capacity):
    """各品物を0回か1回選ぶナップサック。価値の最大値。O(NW)、領域O(W)。

    itemsは(weight,value)の列。weightは非負整数、capacityも非負整数。
    重さの合計がcapacity以下。何も選ばなくてもよく、価値が負でも可。
    dp[w]は重さ「ちょうどw」の最大価値、未到達は-∞。
    重さを大きい方から更新し、同じ品物の重複使用を防ぐ。復元は行わない。
    重さ0の品物も1回まで。Wが10^9等ならこのDPは使えない。

    入力形式:
        N W
        weight_1 value_1
        ...
        weight_N value_N

    入力例:
        3 5
        2 3
        3 4
        4 5

    出力例:
        7

    読み込み・呼び出し例:
        n, w = map(int, input().split())
        items = [tuple(map(int, input().split())) for _ in range(n)]
        print(mogura_knapsack01(items, w))
    """
    assert capacity >= 0
    dp = [float('-inf')] * (capacity + 1)
    dp[0] = 0
    for weight, value in items:
        assert weight >= 0
        for total in range(capacity, weight - 1, -1):
            dp[total] = max(dp[total], dp[total - weight] + value)
    return max(dp)


def mogura_sequence_dp(scores, transition_score):
    """各位置でK状態から1つ選ぶ最大スコア。O(NK²)、DP領域O(K)。

    scores[i][s]: i番目で状態sを選ぶ得点。Noneなら選択不可。
    transition_score[p][s]: 直前pから今回sへ移る追加得点。Noneなら移動不可。
    最初の位置には遷移得点を加えない。空の列は0、実現不能ならNone。
    scoresの各行はK要素、遷移表はK×K。Kは1以上。
    「前日と同じ活動禁止」なら遷移表の対角をNone、他を0にする。
    「雨→晴れだけボーナス」ならその要素のみ得点を入れる。
    dpは前の位置、ndpは今回。別配列にして同じ位置の更新の混入を防ぐ。

    入力形式:
        N K
        score_1,1 ... score_1,K
        ...（N行。隣の日は違う活動を選ぶ）

    入力例:
        3 2
        10 1
        10 1
        10 1

    出力例:
        21

    読み込み・呼び出し例:
        n, k = map(int, input().split())
        scores = [list(map(int, input().split())) for _ in range(n)]
        transitions = [[None if p == s else 0 for s in range(k)] for p in range(k)]
        answer = mogura_sequence_dp(scores, transitions)
        print(-1 if answer is None else answer)
    """
    k = len(transition_score)
    if not k or any(len(row) != k for row in transition_score):
        raise ValueError('遷移表は空でないK×K行列です')
    iterator = iter(scores)
    first = next(iterator, None)
    if first is None:
        return 0
    if len(first) != k:
        raise ValueError('scoresの各行はK要素です')
    dp = list(first)
    for row in iterator:
        if len(row) != k:
            raise ValueError('scoresの各行はK要素です')
        ndp = [None] * k
        for previous, value in enumerate(dp):
            if value is None:
                continue
            for state, bonus in enumerate(transition_score[previous]):
                if bonus is None or row[state] is None:
                    continue
                candidate = value + bonus + row[state]
                if ndp[state] is None or candidate > ndp[state]:
                    ndp[state] = candidate
        dp = ndp
    reachable = [value for value in dp if value is not None]
    return max(reachable) if reachable else None


def mogura_digit_dp(bound, initial_state, transition, accept, *, include_zero=False, mod=None):
    """0以上bound以下の整数で条件を満たす個数。既定では0を除く。

    bound: 非負整数または数字だけの10進文字列。長い上限は文字列で渡せる。
    initial_state: まだ有効な桁を読んでいない状態（hash可能、None以外）。
    transition(state,digit): 次の状態。Noneを返すとその桁の選択を禁止。
    accept(state): 最後に数える状態ならTrue。関数は副作用を持たせない。
    状態は辞書のキーなので不変・hash可能とする。mod省略なら正確な個数。
    先頭ゼロにはtransitionを呼ばない。0自身だけは、有効桁0を1回読んだ
    transition(initial_state,0)で判定する。桁数・使用数字を数える場合も同じ。
    管理する状態は(問題固有の状態, 上限と一致するか, 有効桁を読んだか)。
    D桁、各桁で最大S状態ならO(D*10*S)回の遷移、DP領域O(S)。
    コールバック・辞書の定数倍があり、状態数が多いときは専用配列DPも検討。

    入力形式:
        N K
        （1以上N以下で、各桁の和がKの倍数である整数の個数）

    入力例:
        20 3

    出力例:
        6

    読み込み・呼び出し例:
        n, k = input().split()
        k = int(k)
        answer = mogura_digit_dp(n, 0, lambda s, d: (s + d) % k, lambda s: s == 0)
        print(answer)
    """
    text = str(bound)
    if not text or any(c < '0' or c > '9' for c in text):
        raise ValueError('boundは非負整数または10進数字の文字列です')
    if initial_state is None:
        raise ValueError('Noneは遷移禁止のために予約されています')
    if mod is not None and mod <= 0:
        raise ValueError('modは正です')
    text = text.lstrip('0') or '0'
    dp = {(initial_state, True, False): 1}
    for char in text:
        bound_digit = ord(char) - 48
        ndp = {}
        for (state, tight, started), count in dp.items():
            for digit in range((bound_digit if tight else 9) + 1):
                next_started = started or digit != 0
                next_state = transition(state, digit) if next_started else state
                if next_state is None:
                    continue
                key = (next_state, tight and digit == bound_digit, next_started)
                total = ndp.get(key, 0) + count
                ndp[key] = total if mod is None else total % mod
        dp = ndp
    answer = 0
    for (state, tight, started), count in dp.items():
        if not started:
            if not include_zero:
                continue
            state = transition(initial_state, 0)
        if state is not None and accept(state):
            answer += count
    return answer if mod is None else answer % mod
