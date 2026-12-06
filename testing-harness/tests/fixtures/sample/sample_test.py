# A fixture for the harness's own tests: unittest cases (one fails on purpose) and a pytest-style function.
import unittest


class Sample(unittest.TestCase):
    def test_passes(self):
        self.assertEqual(2 + 2, 4)

    def test_fails(self):
        self.assertEqual(2 + 2, 5, "fails on purpose")


class Database(unittest.TestCase):
    def test_schema_has_the_table(self):
        self.assertIn("customer", ["customer", "order"])


def test_pytest_function():
    assert True
