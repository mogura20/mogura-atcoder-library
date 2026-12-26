"""シンプル版探索のコピー保護・受理・固定深さを検証する。"""

import itertools
import random
import unittest

from mogura.heuristic_simple import mogura_anneal_simple, mogura_beam_search_simple
from tools.bundle import mogura_bundle


class MoguraSimpleHeuristics(unittest.TestCase):
    def test_anneal_accepts_worse_but_keeps_independent_best(self):
        initial = {'values': [0]}
        visited = []
        changes = iter([2, 1, -100])

        def neighbor(state, rng):
            visited.append(state['values'][0])
            state['values'][0] = next(changes)

        best, value = mogura_anneal_simple(initial, lambda s: s['values'][0], neighbor,
                                          steps=3, start_temp=10**6, end_temp=10**6)
        self.assertEqual(visited, [0, 2, 1])  # 悪化した1も現在解として受理されている。
        self.assertEqual((best, value), ({'values': [2]}, 2))
        self.assertEqual(initial, {'values': [0]})
        best['values'][0] = 99
        self.assertEqual(initial, {'values': [0]})

    def test_anneal_rejection_does_not_change_current(self):
        visited = []
        changes = iter([2, -100, 3])

        def neighbor(state, rng):
            visited.append(state[0])
            state[0] = next(changes)

        self.assertEqual(mogura_anneal_simple([0], lambda s: s[0], neighbor,
                                              steps=3, start_temp=0.001, end_temp=0.001), ([3], 3))
        self.assertEqual(visited, [0, 2, 2])

    def test_anneal_seed_objective_and_zero_steps(self):
        initial = [0, 3, 1, 4, 2]

        def score(state):
            return -sum(abs(x - y) for x, y in zip(state, state[1:]))

        def neighbor(state, rng):
            i, j = rng.sample(range(len(state)), 2)
            state[i], state[j] = state[j], state[i]

        first = mogura_anneal_simple(initial, score, neighbor, steps=100, seed=7)
        self.assertEqual(first, mogura_anneal_simple(initial, score, neighbor, steps=100, seed=7))
        self.assertEqual(sorted(first[0]), sorted(initial))
        self.assertEqual(first[1], score(first[0]))
        self.assertGreaterEqual(first[1], score(initial))
        self.assertEqual(initial, [0, 3, 1, 4, 2])

        def unused(state, rng):
            self.fail('steps=0で近傍を呼んではいけません')

        best, value = mogura_anneal_simple(initial, score, unused, steps=0)
        self.assertEqual((best, value), (initial, score(initial)))
        self.assertIsNot(best, initial)
        # 線形冷却の終端が丸めで0になるのを防ぐ。
        best, value = mogura_anneal_simple([0], lambda s: -s[0],
                                          lambda s, rng: s.__setitem__(0, s[0] + 1),
                                          steps=2, start_temp=10**300, end_temp=10**-300)
        self.assertEqual((best, value), ([0], 0))

    def test_beam_wide_search_matches_exhaustive_search(self):
        rng = random.Random(20261226)
        for n in range(8):
            weights = [rng.randrange(-10, 11) for _ in range(n)]
            target = rng.randrange(-15, 16)

            def score(state):
                return -abs(sum(w * bit for w, bit in zip(weights, state)) - target)

            best, value = mogura_beam_search_simple((), lambda s: [s + (0,), s + (1,)],
                                                    score, steps=n, width=2**n)
            expected = max(score(path) for path in itertools.product((0, 1), repeat=n))
            self.assertEqual(value, expected)
            self.assertEqual(value, score(best))
            self.assertEqual(len(best), n)

    def test_beam_width_and_fixed_depth(self):
        graph = {'start': ['high', 'low'], 'high': ['bad'], 'low': ['good']}
        scores = {'start': 0, 'high': 5, 'low': 4, 'bad': -100, 'good': 100}
        expand = lambda s: graph.get(s, [])
        self.assertEqual(mogura_beam_search_simple('start', expand, scores.get, 2, width=1), ('bad', -100))
        self.assertEqual(mogura_beam_search_simple('start', expand, scores.get, 2, width=2), ('good', 100))
        self.assertEqual(mogura_beam_search_simple('start', expand, scores.get, 3), (None, None))
        # 途中の行き止まりを、指定深さの完成状態として返さない。
        graph = {'start': ['done', 'middle'], 'middle': ['last']}
        scores = {'start': 0, 'done': 999, 'middle': 0, 'last': 1}
        self.assertEqual(mogura_beam_search_simple('start', lambda s: graph.get(s, []),
                                                  scores.get, 2), ('last', 1))

    def test_beam_noncomparable_ties_and_zero_steps(self):
        initial = {'values': []}
        children = lambda s: [{'values': [2]}, {'values': [1]}]
        best, value = mogura_beam_search_simple(initial, children, lambda s: 0, 1, width=1)
        self.assertEqual((best, value), ({'values': [2]}, 0))
        self.assertEqual(initial, {'values': []})
        best, value = mogura_beam_search_simple(initial, children, lambda s: 0, 0)
        best['values'].append(5)
        self.assertEqual(initial, {'values': []})
        self.assertEqual(mogura_beam_search_simple(0, lambda s: [], lambda s: s, 1), (None, None))

    def test_invalid_settings(self):
        for settings in ({'steps': -1}, {'end_temp': 0}, {'start_temp': float('inf')},
                         {'end_temp': float('nan')}, {'start_temp': 1, 'end_temp': 2}):
            with self.assertRaises(ValueError):
                mogura_anneal_simple([0], lambda s: s[0], lambda s, rng: None, **settings)
        for steps, width in [(-1, 1), (1, 0), (0, -1)]:
            with self.assertRaises(ValueError):
                mogura_beam_search_simple(0, lambda s: [], lambda s: s, steps, width)

    def test_standalone_bundle(self):
        main = '''from mogura.heuristic_simple import mogura_anneal_simple, mogura_beam_search_simple
initial = [0]
best, value = mogura_anneal_simple(initial, lambda s: s[0],
    lambda s, rng: s.__setitem__(0, s[0] + 1), steps=3)
assert (best, value) == ([3], 3) and initial == [0]
assert mogura_beam_search_simple(0, lambda x: [x + 1, x + 2], lambda x: x, 2, 1) == (4, 4)
'''
        code = mogura_bundle(['heuristic_simple'], main)
        self.assertNotIn('from mogura.', code)
        exec(compile(code, '<simple-bundle>', 'exec'), {})


if __name__ == '__main__':
    unittest.main()
