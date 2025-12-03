import unittest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from redkit.utils import parse_selection

class TestMenuParsing(unittest.TestCase):

    def test_empty_input(self):
        self.assertEqual(parse_selection("", 10), [])

    def test_single_number(self):
        self.assertEqual(parse_selection("3", 10), [3])

    def test_comma_separated_numbers(self):
        self.assertEqual(parse_selection("1,5,2", 10), [1, 2, 5])

    def test_range_of_numbers(self):
        self.assertEqual(parse_selection("2-5", 10), [2, 3, 4, 5])

    def test_mixed_input(self):
        self.assertEqual(parse_selection("1, 3-5, 8", 10), [1, 3, 4, 5, 8])

    def test_with_whitespace(self):
        self.assertEqual(parse_selection("  1 ,  3-5,8  ", 10), [1, 3, 4, 5, 8])

    def test_all_keyword(self):
        self.assertEqual(parse_selection("all", 5), [1, 2, 3, 4, 5])

    def test_out_of_bounds_numbers(self):
        self.assertEqual(parse_selection("1, 15, 2-5", 10), [1, 2, 3, 4, 5])

    def test_malformed_input(self):
        self.assertEqual(parse_selection("a, 1, 2-b, 5", 10), [1, 5])

    def test_overlapping_ranges(self):
        self.assertEqual(parse_selection("1-4, 3-6", 10), [1, 2, 3, 4, 5, 6])

if __name__ == '__main__':
    unittest.main()
