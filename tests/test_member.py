"""Unit tests for the Member class."""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from library_system.member import Member


class TestMember(unittest.TestCase):

    def setUp(self):
        self.member = Member("Alice Johnson", "MEM001")

    def test_initial_state(self):
        self.assertEqual(self.member.borrowed_books, [])
        self.assertEqual(self.member.max_books, Member.DEFAULT_MAX_BOOKS)

    def test_can_borrow_when_under_limit(self):
        self.assertTrue(self.member.can_borrow())

    def test_borrow_book_success(self):
        success, msg = self.member.borrow_book("9781491946008")
        self.assertTrue(success)
        self.assertIn("9781491946008", self.member.borrowed_books)

    def test_borrow_same_book_twice(self):
        self.member.borrow_book("9781491946008")
        success, msg = self.member.borrow_book("9781491946008")
        self.assertFalse(success)

    def test_borrow_limit_enforced(self):
        member = Member("Bob", "MEM002", max_books=2)
        member.borrow_book("ISBN1")
        member.borrow_book("ISBN2")
        success, msg = member.borrow_book("ISBN3")
        self.assertFalse(success)
        self.assertIn("max borrow limit", msg)

    def test_return_book_success(self):
        self.member.borrow_book("9781491946008")
        success, msg = self.member.return_book("9781491946008")
        self.assertTrue(success)
        self.assertNotIn("9781491946008", self.member.borrowed_books)

    def test_return_book_not_borrowed(self):
        success, msg = self.member.return_book("UNKNOWN_ISBN")
        self.assertFalse(success)

    def test_books_count(self):
        self.member.borrow_book("ISBN1")
        self.member.borrow_book("ISBN2")
        self.assertEqual(self.member.books_count(), 2)

    def test_to_dict_and_from_dict_roundtrip(self):
        self.member.borrow_book("ISBN1")
        data = self.member.to_dict()
        rebuilt = Member.from_dict(data)
        self.assertEqual(rebuilt.name, self.member.name)
        self.assertEqual(rebuilt.member_id, self.member.member_id)
        self.assertEqual(rebuilt.borrowed_books, self.member.borrowed_books)


if __name__ == '__main__':
    unittest.main()
