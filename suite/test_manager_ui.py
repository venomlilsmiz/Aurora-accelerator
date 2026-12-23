import itertools
import unittest
from manager import selection_plan, COMPONENTS

class ManagerSelectionTests(unittest.TestCase):
    def test_all_selection_combinations_even_with_generator(self):
        names=[component[0] for component in COMPONENTS]
        for size in range(4):
            for chosen in itertools.combinations(names,size):
                self.assertEqual(selection_plan(n for n in chosen),list(chosen))
