"""重複なしの順序付き集合をPythonのsetと照合する。"""

import bisect
import random
import unittest

from mogura.ordered_set import MoguraSortedSet
from mogura.ordered_multiset import MoguraSortedMultiset
from tools.bundle import mogura_bundle


class MoguraOrderedSetTests(unittest.TestCase):
    def check_contents(self, values, reference, x):
        ordered = sorted(reference)
        self.assertEqual(list(values), ordered)
        self.assertEqual(len(values), len(reference))
        self.assertEqual(x in values, x in reference)
        self.assertEqual(values.count(x), int(x in reference))
        left, right = bisect.bisect_left(ordered, x), bisect.bisect_right(ordered, x)
        self.assertEqual(values.bisect_left(x), left)
        self.assertEqual(values.bisect_right(x), right)
        self.assertEqual(values.lt(x), ordered[left - 1] if left else None)
        self.assertEqual(values.le(x), ordered[right - 1] if right else None)
        self.assertEqual(values.ge(x), ordered[left] if left < len(ordered) else None)
        self.assertEqual(values.gt(x), ordered[right] if right < len(ordered) else None)
        if ordered:
            k = len(ordered) // 2
            self.assertEqual(values[k], ordered[k])
            self.assertEqual(values[k - len(ordered)], ordered[k])
        for invalid in (len(ordered), -len(ordered) - 1):
            with self.assertRaises(IndexError):
                values[invalid]

    def test_duplicates_and_multiset_unchanged(self):
        initial = [5, 2, 2, 5]
        values = MoguraSortedSet(iter(initial))
        self.assertEqual(initial, [5, 2, 2, 5])
        self.assertFalse(values.add(2))
        self.assertTrue(values.add(4))
        self.assertEqual(list(values), [2, 4, 5])
        self.assertTrue(values.discard(2))
        self.assertFalse(values.discard(2))
        self.assertEqual(list(values), [4, 5])
        multiset = MoguraSortedMultiset(initial)
        multiset.add(2)
        self.assertEqual(multiset.count(2), 3)

    def test_random_operations_against_set(self):
        rng = random.Random(20261226)
        values, reference = MoguraSortedSet(), set()
        for _ in range(4000):
            x = rng.randrange(-250, 251)
            if rng.randrange(2):
                self.assertEqual(values.add(x), x not in reference)
                reference.add(x)
            else:
                self.assertEqual(values.discard(x), x in reference)
                reference.discard(x)
            self.check_contents(values, reference, rng.randrange(-260, 261))

    def test_growth_split_shrink_and_refill(self):
        values = MoguraSortedSet()
        for cycle in range(2):
            for x in range(2000):
                self.assertTrue(values.add(x))
                self.assertFalse(values.add(x))
            self.assertEqual(list(values), list(range(2000)))
            self.assertEqual([values[k] for k in range(len(values))], list(range(2000)))
            for x in range(2000):
                self.assertTrue(values.discard(x))
                if x % 100 == 0:
                    self.check_contents(values, set(range(x + 1, 2000)), x)
            self.check_contents(values, set(), 0)

    def test_comparable_values_need_no_hash(self):
        for initial, added in [(['b', 'a', 'a'], 'c'),
                               ([(2, 1), (1, 3), (2, 1)], (3, 0)),
                               ([[2], [1], [2]], [3])]:
            values = MoguraSortedSet(initial)
            self.assertEqual(len(values), 2)
            self.assertFalse(values.add(initial[0]))
            self.assertTrue(values.add(added))
            self.assertEqual(values[-1], added)

    def test_bundle_is_standalone_and_includes_dependency_once(self):
        main = '''from mogura.ordered_set import MoguraSortedSet
from mogura.ordered_multiset import MoguraSortedMultiset
s = MoguraSortedSet([2, 2, 5])
assert list(s) == [2, 5]
assert not s.add(2)
assert s.add(4)
assert s.ge(3) == 4
assert s.discard(2)
assert list(s) == [4, 5]
assert MoguraSortedMultiset([2, 2]).count(2) == 2
'''
        code = mogura_bundle(['ordered_set', 'ordered_multiset'], main)
        self.assertNotIn('from mogura.', code)
        self.assertEqual(code.count('class MoguraSortedMultiset:'), 1)
        exec(compile(code, '<ordered-set-bundle>', 'exec'), {})
