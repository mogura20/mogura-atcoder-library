"""頻出テンプレートを独立な愚直解・全探索と比較する。"""

import bisect
import collections
import itertools
import contextlib
import io
from unittest.mock import patch
from pathlib import Path
import random
import subprocess
import sys
import unittest

from mogura.imos import MoguraImos, MoguraImos2D
from mogura.window import mogura_subarrays_distinct_leq, mogura_subarrays_cover
from mogura.prefix_count import (mogura_count_subarrays_sum, mogura_count_subarrays_divisible,
                                 mogura_count_subarrays_sum_between)
from mogura.ordered_multiset import MoguraSortedMultiset
from mogura.interval_set import MoguraIntervalSet
from mogura.dp_patterns import mogura_knapsack01, mogura_sequence_dp, mogura_digit_dp
from mogura.dfs_patterns import mogura_dfs_events, mogura_tree_euler
from mogura.median import MoguraMedian
from mogura.doubling import MoguraDoubling
from mogura.functional_graph import mogura_functional_graph
from mogura.sweep import mogura_distinct_cover_segments, mogura_interval_schedule
from mogura.graph_patterns import mogura_grid_bfs, mogura_bipartite
from tools.bundle import MODULES, mogura_bundle


class MoguraFrequentPatterns(unittest.TestCase):
    def setUp(self):
        self.rng = random.Random(20261128)

    def test_imos_rebuild_and_rectangles(self):
        for n in range(15):
            imos, plain = MoguraImos(n), [0] * n
            for _ in range(50):
                l, r = sorted(self.rng.choices(range(n + 1), k=2))
                value = self.rng.randrange(-5, 6)
                imos.add(l, r, value)
                for i in range(l, r):
                    plain[i] += value
                self.assertEqual(imos.build(), plain)
                self.assertEqual(imos.build(), plain)
        for h, w in itertools.product(range(5), repeat=2):
            imos, plain = MoguraImos2D(h, w), [[0] * w for _ in range(h)]
            for _ in range(30):
                top, bottom = sorted(self.rng.choices(range(h + 1), k=2))
                left, right = sorted(self.rng.choices(range(w + 1), k=2))
                x = self.rng.randrange(-3, 4)
                imos.add(top, left, bottom, right, x)
                for r in range(top, bottom):
                    for c in range(left, right):
                        plain[r][c] += x
                self.assertEqual(imos.build(), plain)
                self.assertEqual(imos.build(), plain)

    def test_windows_and_prefix_counts(self):
        for _ in range(250):
            a = [self.rng.randrange(-2, 4) for _ in range(self.rng.randrange(12))]
            windows = [a[l:r] for l in range(len(a)) for r in range(l + 1, len(a) + 1)]
            k = self.rng.randrange(-1, 6)
            good = [w for w in windows if len(set(w)) <= k]
            self.assertEqual(mogura_subarrays_distinct_leq(iter(a), k),
                             (len(good), max(map(len, good), default=0)))
            required = self.rng.choices(range(-2, 5), k=self.rng.randrange(5))
            expected = sum(set(required) <= set(w) for w in windows)
            self.assertEqual(mogura_subarrays_cover(iter(a), required), expected)
            target = self.rng.randrange(-5, 6)
            self.assertEqual(mogura_count_subarrays_sum(a, target), sum(sum(w) == target for w in windows))
            modulus = self.rng.randrange(1, 8)
            self.assertEqual(mogura_count_subarrays_divisible(a, modulus), sum(sum(w) % modulus == 0 for w in windows))
            lo, hi = self.rng.randrange(-6, 7), self.rng.randrange(-6, 7)
            self.assertEqual(mogura_count_subarrays_sum_between(iter(a), lo, hi),
                             sum(lo <= sum(w) <= hi for w in windows))
        with self.assertRaises(ValueError):
            mogura_count_subarrays_divisible([], 0)

    def test_sorted_multiset_random_and_duplicates(self):
        s, plain = MoguraSortedMultiset(), []
        for step in range(5000):
            x = self.rng.randrange(-100, 101)
            if step < 1500 or self.rng.randrange(2):
                s.add(x)
                bisect.insort(plain, x)
            else:
                found = x in plain
                self.assertEqual(s.discard(x), found)
                if found:
                    plain.remove(x)
            self.assertEqual(len(s), len(plain))
            self.assertEqual(s.bisect_left(x), bisect.bisect_left(plain, x))
            self.assertEqual(s.bisect_right(x), bisect.bisect_right(plain, x))
            self.assertEqual(s.count(x), plain.count(x))
            self.assertEqual(x in s, x in plain)
            for method, pred, reverse in [('lt', lambda a: a < x, True),
                                           ('le', lambda a: a <= x, True),
                                           ('gt', lambda a: a > x, False),
                                           ('ge', lambda a: a >= x, False)]:
                good = [a for a in plain if pred(a)]
                self.assertEqual(getattr(s, method)(x), (good[-1] if reverse else good[0]) if good else None)
            if plain:
                index = self.rng.randrange(-len(plain), len(plain))
                self.assertEqual(s[index], plain[index])
            if step % 200 == 0:
                self.assertEqual(list(s), plain)
        for value in plain[:]:
            self.assertTrue(s.discard(value))
        self.assertEqual(list(s), [])
        with self.assertRaises(IndexError):
            _ = s[0]
        # 同じ値が複数バケットへまたがる場合、単調挿入、縮小後の再追加。
        for values in ([7] * 1200, list(range(1500)), list(range(1500, 0, -1))):
            s = MoguraSortedMultiset()
            for x in values:
                s.add(x)
            self.assertEqual(list(s), sorted(values))
            self.assertEqual(s.count(7), values.count(7))
            for x in values:
                self.assertTrue(s.discard(x))
            s.add((1, 2))
            self.assertEqual(s.ge((1,)), (1, 2))

    def test_interval_set_against_integer_points(self):
        intervals, points = MoguraIntervalSet(), set()
        for _ in range(1500):
            l, r = sorted(self.rng.choices(range(-20, 21), k=2))
            before = len(points)
            if self.rng.randrange(2):
                points.update(range(l, r))
                self.assertEqual(intervals.add(l, r), len(points) - before)
            else:
                points.difference_update(range(l, r))
                self.assertEqual(intervals.discard(l, r), before - len(points))
            self.assertEqual(intervals.covered_length, len(points))
            ranges = intervals.intervals()
            self.assertTrue(all(a[1] < b[0] for a, b in zip(ranges, ranges[1:])))
            self.assertEqual({x for a, b in ranges for x in range(a, b)}, points)
            for x in range(-21, 22):
                self.assertEqual(intervals.contains(x), x in points)
        huge = 10**100
        intervals = MoguraIntervalSet()
        self.assertEqual(intervals.add(-huge, huge), 2 * huge)
        self.assertTrue(intervals.contains(huge - 1))
        self.assertFalse(intervals.contains(huge))
        self.assertEqual(intervals.discard(-2, 3), 5)
        self.assertEqual(intervals.intervals(), [(-huge, -2), (3, huge)])

    def test_knapsack_and_small_state_dp_bruteforce(self):
        for _ in range(180):
            items = [(self.rng.randrange(5), self.rng.randrange(-3, 8)) for _ in range(self.rng.randrange(8))]
            capacity = self.rng.randrange(12)
            expected = max(sum(items[i][1] for i in range(len(items)) if mask >> i & 1)
                           for mask in range(1 << len(items))
                           if sum(items[i][0] for i in range(len(items)) if mask >> i & 1) <= capacity)
            self.assertEqual(mogura_knapsack01(iter(items), capacity), expected)
            n, k = self.rng.randrange(6), self.rng.randrange(1, 4)
            scores = [[self.rng.choice([None, -4, 0, 3]) for _ in range(k)] for _ in range(n)]
            transitions = [[self.rng.choice([None, -2, 0, 5]) for _ in range(k)] for _ in range(k)]
            totals = []
            for path in itertools.product(range(k), repeat=n):
                if any(scores[i][s] is None for i, s in enumerate(path)):
                    continue
                if any(transitions[a][b] is None for a, b in zip(path, path[1:])):
                    continue
                totals.append(sum(scores[i][s] for i, s in enumerate(path)) +
                              sum(transitions[a][b] for a, b in zip(path, path[1:])))
            self.assertEqual(mogura_sequence_dp(iter(scores), transitions), max(totals, default=None))

    def test_digit_dp_zero_leading_zero_masks_mod(self):
        for _ in range(100):
            n, k = self.rng.randrange(500), self.rng.randrange(1, 8)
            forbidden = set(self.rng.sample(range(10), 2))
            def transition(remainder, digit):
                return None if digit in forbidden else (remainder + digit) % k
            for include_zero in (False, True):
                expected = sum(not any(int(c) in forbidden for c in str(x)) and
                               sum(map(int, str(x))) % k == 0 for x in range(0 if include_zero else 1, n + 1))
                self.assertEqual(mogura_digit_dp('000' + str(n), 0, transition, lambda s: s == 0,
                                                include_zero=include_zero), expected)
                self.assertEqual(mogura_digit_dp(n, 0, transition, lambda s: s == 0,
                                                include_zero=include_zero, mod=7), expected % 7)
        for n in (0, 9, 101, 333):
            expected = sum(len(set(str(x))) == 1 for x in range(n + 1))
            self.assertEqual(mogura_digit_dp(n, 0, lambda s, d: s | (1 << d),
                                            lambda s: s > 0 and s & (s - 1) == 0, include_zero=True), expected)
        # 100桁の上限も整数変換せず処理する。
        self.assertEqual(mogura_digit_dp('9' * 100, 0, lambda s, d: 0, lambda s: True), 10**100 - 1)
        for invalid in (-1, '1.0', ''):
            with self.assertRaises(ValueError):
                mogura_digit_dp(invalid, 0, lambda s, d: s, lambda s: True)

    def test_dfs_events_recursive_reference_and_euler(self):
        for n in range(1, 40):
            graph = [[] for _ in range(n)]
            for v in range(1, n):
                p = self.rng.randrange(v)
                graph[v].append(p)
                graph[p].append(v)
            reference, seen = [], set()
            def visit(v, parent):
                seen.add(v)
                reference.append((True, v, parent))
                for to in graph[v]:
                    if to not in seen:
                        visit(to, v)
                reference.append((False, v, parent))
            visit(0, -1)
            self.assertEqual(list(mogura_dfs_events(graph, 0)), reference)
            tin, tout, order, parents = mogura_tree_euler(graph)
            for v in range(n):
                descendants = []
                for u in range(n):
                    a = u
                    while a != -1 and a != v:
                        a = parents[a]
                    if a == v:
                        descendants.append(u)
                self.assertEqual(sorted(order[tin[v]:tout[v]]), descendants)
            # 木でない閉路・自己ループでも各頂点のenter/exitは各1回。
            graph[0].extend([0, n - 1])
            graph[n - 1].append(0)
            self.assertEqual(collections.Counter(v for entering, v, p in mogura_dfs_events(graph) if entering),
                             collections.Counter(range(n)))
        self.assertEqual(mogura_tree_euler([]), ([], [], [], []))
        with self.assertRaises(ValueError):
            mogura_tree_euler([[], []])
        n = 20000
        chain = [[v - 1] * (v > 0) + [v + 1] * (v + 1 < n) for v in range(n)]
        tin, tout, order, parent = mogura_tree_euler(chain)
        self.assertEqual(tin, list(range(n)))
        self.assertEqual(tout, [n] * n)
        self.assertEqual(list(mogura_dfs_events([[], []], [1])), [(True, 1, -1), (False, 1, -1)])

    def test_median_and_doubling(self):
        median, plain = MoguraMedian(), []
        self.assertEqual(median.absolute_sum(), 0)
        with self.assertRaises(ValueError):
            median.median()
        for _ in range(1000):
            x = self.rng.randrange(-1000, 1001)
            median.add(x)
            bisect.insort(plain, x)
            m = plain[(len(plain) - 1) // 2]
            self.assertEqual(median.median(), m)
            self.assertEqual(median.absolute_sum(), sum(abs(x - m) for x in plain))
        for n in range(1, 20):
            nxt = [self.rng.randrange(n) for _ in range(n)]
            values = [self.rng.randrange(-10, 11) for _ in range(n)]
            db = MoguraDoubling(nxt, 100, values=values)
            for _ in range(30):
                start, steps = self.rng.randrange(n), self.rng.randrange(101)
                to, total = start, 0
                for i in range(steps):
                    total += values[to]
                    to = nxt[to]
                self.assertEqual(db.jump(start, steps), to)
                self.assertEqual(db.fold(start, steps), (to, total))
        strings = MoguraDoubling([1, 2, 0], 30, values=['a', 'b', 'c'], identity='')
        for steps in range(31):
            self.assertEqual(strings.fold(0, steps)[1], ('abc' * 10)[:steps])
        self.assertEqual(MoguraDoubling([0], 10**18).jump(0, 10**18), 0)
        with self.assertRaises(ValueError):
            MoguraDoubling([0], 0).fold(0, 0)

    def test_functional_graph_exhaustive(self):
        # 5頂点までの全写像を列挙し、各始点から同じ頂点に戻るまで歩いて比較。
        for n in range(6):
            for mapping in itertools.product(range(n), repeat=n):
                nxt = list(mapping)
                is_cycle, cycles, distance = mogura_functional_graph(nxt)
                self.assertEqual(nxt, list(mapping))
                expected_cycles, expected_distance = [], []
                for start in range(n):
                    path = []
                    v = start
                    while v not in path:
                        path.append(v)
                        v = mapping[v]
                    expected_distance.append(path.index(v))
                    if v == start and start == min(path):
                        expected_cycles.append(path)
                self.assertEqual(is_cycle, [d == 0 for d in expected_distance])
                self.assertEqual(cycles, expected_cycles)
                self.assertEqual(distance, expected_distance)

    def test_functional_graph_long_chain(self):
        n = 20000
        nxt = list(range(1, n)) + [n - 2]
        is_cycle, cycles, distance = mogura_functional_graph(nxt)
        self.assertEqual(is_cycle, [False] * (n - 2) + [True, True])
        self.assertEqual(cycles, [[n - 2, n - 1]])
        self.assertEqual(distance, list(range(n - 2, -1, -1)) + [0])

    def test_sweep_and_scheduling(self):
        for _ in range(150):
            intervals = []
            for _ in range(self.rng.randrange(10)):
                l, r = sorted(self.rng.choices(range(-4, 6), k=2))
                intervals.append((l, r, self.rng.randrange(3)))
            result = mogura_distinct_cover_segments(intervals)
            for x in range(-4, 5):
                expected = len({label for l, r, label in intervals if l <= x < r})
                found = next((count for l, r, count in result if l <= x < r), 0)
                self.assertEqual(found, expected)
            nonempty = [(l, r) for l, r, label in intervals if l < r]
            chosen = mogura_interval_schedule(nonempty)
            self.assertTrue(all(nonempty[a][1] <= nonempty[b][0] for a, b in zip(chosen, chosen[1:])))
            expected = 0
            for mask in range(1 << len(nonempty)):
                selected = sorted(nonempty[i] for i in range(len(nonempty)) if mask >> i & 1)
                if all(a[1] <= b[0] for a, b in zip(selected, selected[1:])):
                    expected = max(expected, len(selected))
            self.assertEqual(len(chosen), expected)
        with self.assertRaises(ValueError):
            mogura_interval_schedule([(1, 1)])

    def test_grid_and_bipartite(self):
        for _ in range(100):
            h, w = self.rng.randrange(1, 6), self.rng.randrange(1, 6)
            grid = [['#' if self.rng.randrange(4) == 0 else '.' for _ in range(w)] for _ in range(h)]
            starts = [(r, c) for r in range(h) for c in range(w) if grid[r][c] == '.' and self.rng.randrange(5) == 0]
            # 独立な反復緩和で複数始点距離を計算。
            inf = h * w + 1
            reference = [[inf] * w for _ in range(h)]
            for r, c in starts:
                reference[r][c] = 0
            for _ in range(h * w):
                for r in range(h):
                    for c in range(w):
                        if grid[r][c] == '#':
                            continue
                        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                            if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != '#':
                                reference[r][c] = min(reference[r][c], reference[nr][nc] + 1)
            self.assertEqual(mogura_grid_bfs(grid, starts + starts),
                             [[-1 if x == inf else x for x in row] for row in reference])
        for n in range(8):
            for _ in range(30):
                graph = [[] for _ in range(n)]
                edges = [(u, v) for u in range(n) for v in range(u, n) if self.rng.randrange(5) == 0]
                for u, v in edges:
                    graph[u].append(v)
                    graph[v].append(u)
                possible = any(all(((mask >> u) ^ (mask >> v)) & 1 for u, v in edges) for mask in range(1 << n))
                colors, cycle = mogura_bipartite(graph)
                self.assertEqual(colors is not None, possible)
                if possible:
                    self.assertTrue(all(colors[u] != colors[v] for u, v in edges))
                else:
                    self.assertEqual(len(cycle) % 2, 1)
                    self.assertEqual(len(set(cycle)), len(cycle))
                    self.assertTrue(all(v in graph[u] for u, v in zip(cycle, cycle[1:] + cycle[:1])))

    def test_tree_dp_and_path_recipe_bruteforce(self):
        from examples import dfs_tree_dp, dfs_path_colors
        for n in range(1, 11):
            edges = [(v, self.rng.randrange(v)) for v in range(1, n)]
            parents = [-1] + [p for v, p in edges]
            colors = [self.rng.randrange(4) for _ in range(n)]
            edge_text = ''.join(f'{u + 1} {v + 1}\n' for u, v in edges)
            expected_count = sum(all(not (mask >> u & 1 and mask >> v & 1) for u, v in edges)
                                 for mask in range(1 << n))
            expected_path = []
            for vertex in range(n):
                path_colors = set()
                while vertex != -1:
                    path_colors.add(colors[vertex])
                    vertex = parents[vertex]
                expected_path.append(len(path_colors))
            cases = [(dfs_tree_dp, str(n) + '\n' + edge_text, str(expected_count) + '\n'),
                     (dfs_path_colors, str(n) + '\n' + ' '.join(map(str, colors)) + '\n' + edge_text,
                      ' '.join(map(str, expected_path)) + '\n')]
            for module, sample, expected in cases:
                output = io.StringIO()
                with patch('sys.stdin', io.StringIO(sample)), contextlib.redirect_stdout(output):
                    module.main()
                self.assertEqual(output.getvalue(), expected)

    def test_all_new_modules_bundle_and_runnable_recipes(self):
        cases = [('functional_graph.py', 'functional_graph', '8\n2 3 4 5 6 4 8 7\n', '5\n'),
                 ('dp_state_sequence.py', 'dp_patterns', '3 2\n10 1\n10 1\n10 1\n', '21\n'),
                 ('dp_digit_constraints.py', 'dp_patterns', '20 3\n3\n', '5\n'),
                 ('dfs_path_colors.py', 'dfs_patterns', '4\n1 2 1 3\n1 2\n2 3\n1 4\n', '1 2 2 2\n'),
                 ('dfs_tree_dp.py', 'dfs_patterns', '3\n1 2\n1 3\n', '5\n')]
        root = Path(__file__).resolve().parents[1]
        for filename, module, sample, output in cases:
            main_text = (root / 'examples' / filename).read_text()
            for code in (main_text, mogura_bundle([module], main_text)):
                result = subprocess.run([sys.executable, '-c', code], input=sample, text=True,
                                        capture_output=True, cwd=root, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, output)
        # 内部依存の自動追加と全モジュールを一緒にコピーしたときの名前衝突も検査。
        code = mogura_bundle(list(MODULES), '''
from mogura.prefix_count import mogura_count_subarrays_sum_between
from mogura.interval_set import MoguraIntervalSet
s = MoguraIntervalSet()
s.add(0, 3)
print(mogura_count_subarrays_sum_between([2, -1, 2], 1, 2), s.covered_length)
''')
        # Linuxは単一引数の長さに制限があるため、大きな展開コードは標準入力で渡す。
        result = subprocess.run([sys.executable, '-'], input=code, text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, '4 3\n')
        for module in ('prefix_count', 'interval_set'):
            self.assertNotIn('from mogura.', mogura_bundle([module]))


if __name__ == '__main__':
    unittest.main()
