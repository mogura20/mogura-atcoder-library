# Source: https://github.com/mogura20/mogura-atcoder-library/blob/5d291fe4f00f51f793025086f58f7b0595e411ad/examples/functional_graph.py
"""1始まりで与えられた行き先から、サイクル上の頂点数を求める。"""

from mogura.functional_graph import mogura_functional_graph


def main():
    n = int(input())
    nxt = [int(x) - 1 for x in input().split()]
    is_cycle, _, _ = mogura_functional_graph(nxt)
    print(sum(is_cycle))


if __name__ == '__main__':
    main()
