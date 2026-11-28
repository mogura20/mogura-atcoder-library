# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/examples/dp_state_sequence.py
"""mogura: 前日と同じ活動を選べない、N日間の最大得点。

入力形式:
    N K
    score_1,1 ... score_1,K
    ...（N日分、各日K活動の得点）

入力例:
    3 2
    10 1
    10 1
    10 1

出力例:
    21

使い分け:
    直前の活動だけで次に選べる活動が決まるため、過去の全活動列は不要。
    活動を変える費用があるならtransitions[p][s]に負の費用を入れる。
    使用回数制限があるなら状態が足りないため、この関数にそのまま渡せない。
"""

from mogura.dp_patterns import mogura_sequence_dp


def main():
    n, k = map(int, input().split())
    scores = [list(map(int, input().split())) for _ in range(n)]
    # 変更箇所: 前日の状態p→今日の状態sへの制約とボーナス。
    transitions = [[None if p == s else 0 for s in range(k)] for p in range(k)]
    answer = mogura_sequence_dp(scores, transitions)
    print(-1 if answer is None else answer)


if __name__ == '__main__':
    main()
