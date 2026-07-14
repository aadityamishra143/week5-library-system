"""Unit tests for the Book class."""

import unittest
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from library_system.book import Book


class TestBook(unittest.TestCase):

    def setUp(self):
        self.book = Book("Fluent Python", "Luciano Ramalho", "9781491946008", 2022)

    def test_initial_state(self):
        self.assertTrue(self.book.available)
        self.assertIsNone(self.book.borrowed_by)
        self.assertIsNone(self.book.due_date)

    def test_check_out_success(self):
        success, msg = self.book.check_out("MEM001")
        self.assertTrue(success)
        self.assertFalse(self.book.available)
        self.assertEqual(self.book.borrowed_by, "MEM001")
        self.assertIsNotNone(self.book.due_date)

    def test_check_out_already_borrowed(self):
        self.book.check_out("MEM001")
        success, msg = self.book.check_out("MEM002")
        self.assertFalse(success)
        self.assertIn("already checked out", msg)

    def test_return_book_success(self):
        self.book.check_out("MEM001")
        success, msg = self.book.return_book()
        self.assertTrue(success)
        self.assertTrue(self.book.available)
        self.assertIsNone(self.book.borrowed_by)

    def test_return_book_not_borrowed(self):
        success, msg = self.book.return_book()
        self.assertFalse(success)
        self.assertIn("already available", msg)

    def test_is_overdue_false_when_available(self):
        self.assertFalse(self.book.is_overdue())

    def test_is_overdue_true_when_past_due(self):
        self.book.check_out("MEM001", loan_period=-1)  # due date in the past
        self.assertTrue(self.book.is_overdue())

    def test_days_overdue(self):
        self.book.check_out("MEM001", loan_period=-3)
        self.assertGreaterEqual(self.book.days_overdue(), 3)

    def test_to_dict_and_from_dict_roundtrip(self):
        self.book.check_out("MEM001")
        data = self.book.to_dict()
        rebuilt = Book.from_dict(data)
        self.assertEqual(rebuilt.title, self.book.title)
        self.assertEqual(rebuilt.isbn, self.book.isbn)
        self.assertEqual(rebuilt.available, self.book.available)
        self.assertEqual(rebuilt.borrowed_by, self.book.borrowed_by)

    def test_str_representation(self):
        self.assertIn("Fluent Python", str(self.book))
        self.assertIn("Available", str(self.book))


if __name__ == '__main__':
    unittest.main()
