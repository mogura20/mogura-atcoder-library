# Source: https://github.com/mogura20/mogura-atcoder-library/blob/0a477d7ff0e799854132795e589455325a9f35f0/examples/dp_digit_constraints.py
"""mogura: 禁止数字を含まず、桁和がKの倍数になる正整数の個数。

入力形式:
    N K
    forbidden
    （forbiddenは禁じる数字を並べた文字列。禁止なしは-。結果はmod 10^9+7）

入力例:
    20 3
    3

出力例:
    5

問題固有の状態は「ここまでの桁和 mod K」だけ。
上限一致・有効桁の開始はライブラリ側が管理する。
"""

from mogura.dp_patterns import mogura_digit_dp


def main():
    n, k = input().split()
    k = int(k)
    forbidden = {int(c) for c in input().strip() if c != '-'}

    def transition(remainder, digit):
        # 変更箇所1: この数字を使ってよいか。
        if digit in forbidden:
            return None
        # 変更箇所2: 未来の判断に必要な状態を更新する。
        return (remainder + digit) % k

    # 変更箇所3: 最後に数える状態と、個数に対するmod。
    answer = mogura_digit_dp(n, 0, transition, lambda remainder: remainder == 0,
                             mod=10**9 + 7)
    print(answer)


if __name__ == '__main__':
    main()
