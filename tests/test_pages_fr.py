import unittest
from jobs.pages_fr import parse_page
from telecharger import valid_date
import argparse


class ParsingTests(unittest.TestCase):
    def test_platforms(self):
        for project in ("fr", "fr.m"):
            self.assertEqual(parse_page(f"{project} Tour_Eiffel 12 0"), ("Tour_Eiffel", 12))

    def test_exclusions(self):
        for line in ("en Paris 10 0", "fr - 10 0", "fr Aide:Page 10 0",
                     "fr Paris abc 0", "fr Paris -1 0", "fr Paris", ""):
            with self.subTest(line=line):
                self.assertIsNone(parse_page(line))

    def test_date(self):
        self.assertEqual(valid_date("20261101"), "20261101")
        for value in ("20260230", "2026111", "../../tmp"):
            with self.assertRaises(argparse.ArgumentTypeError):
                valid_date(value)


if __name__ == "__main__":
    unittest.main()
