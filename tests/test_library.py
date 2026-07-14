"""Unit tests for the Library class."""

import unittest
import os
import shutil
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from library_system.library import Library


class TestLibrary(unittest.TestCase):

    def setUp(self):
        self.test_dir = 'test_data_tmp'
        os.makedirs(self.test_dir, exist_ok=True)
        self.library = Library(
            books_file=os.path.join(self.test_dir, 'books.json'),
            members_file=os.path.join(self.test_dir, 'members.json'),
        )
        self.library.add_book("Fluent Python", "Luciano Ramalho", "ISBN001", 2022)
        self.library.register_member("Alice Johnson", "MEM001")

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    # -- Book management --
    def test_add_book(self):
        success, msg = self.library.add_book("Clean Code", "Robert Martin", "ISBN002")
        self.assertTrue(success)
        self.assertIn("ISBN002", self.library.books)

    def test_add_duplicate_book(self):
        success, msg = self.library.add_book("Duplicate", "Someone", "ISBN001")
        self.assertFalse(success)

    def test_remove_book(self):
        success, msg = self.library.remove_book("ISBN001")
        self.assertTrue(success)
        self.assertNotIn("ISBN001", self.library.books)

    def test_remove_borrowed_book_fails(self):
        self.library.borrow_book("ISBN001", "MEM001")
        success, msg = self.library.remove_book("ISBN001")
        self.assertFalse(success)

    def test_search_books_by_title(self):
        results = self.library.search_books("fluent", "title")
        self.assertEqual(len(results), 1)

    # -- Member management --
    def test_register_member(self):
        success, msg = self.library.register_member("Bob Smith", "MEM002")
        self.assertTrue(success)
        self.assertIn("MEM002", self.library.members)

    def test_register_duplicate_member(self):
        success, msg = self.library.register_member("Bob Smith", "MEM001")
        self.assertFalse(success)

    # -- Borrowing / returning --
    def test_borrow_book_success(self):
        success, msg = self.library.borrow_book("ISBN001", "MEM001")
        self.assertTrue(success)
        self.assertFalse(self.library.books["ISBN001"].available)
        self.assertIn("ISBN001", self.library.members["MEM001"].borrowed_books)

    def test_borrow_nonexistent_book(self):
        success, msg = self.library.borrow_book("BAD_ISBN", "MEM001")
        self.assertFalse(success)

    def test_borrow_nonexistent_member(self):
        success, msg = self.library.borrow_book("ISBN001", "BAD_MEMBER")
        self.assertFalse(success)

    def test_return_book_success(self):
        self.library.borrow_book("ISBN001", "MEM001")
        success, msg = self.library.return_book("ISBN001", "MEM001")
        self.assertTrue(success)
        self.assertTrue(self.library.books["ISBN001"].available)
        self.assertNotIn("ISBN001", self.library.members["MEM001"].borrowed_books)

    # -- Statistics --
    def test_get_statistics(self):
        self.library.borrow_book("ISBN001", "MEM001")
        stats = self.library.get_statistics()
        self.assertEqual(stats['total_books'], 1)
        self.assertEqual(stats['available_books'], 0)
        self.assertEqual(stats['books_borrowed'], 1)
        self.assertEqual(stats['total_members'], 1)

    # -- Persistence --
    def test_save_and_load_data(self):
        success, msg = self.library.save_data()
        self.assertTrue(success)

        new_library = Library(
            books_file=self.library.books_file,
            members_file=self.library.members_file,
        )
        success, msg = new_library.load_data()
        self.assertTrue(success)
        self.assertIn("ISBN001", new_library.books)
        self.assertIn("MEM001", new_library.members)

    def test_backup_data(self):
        self.library.save_data()
        backup_dir = os.path.join(self.test_dir, 'backup')
        success, msg = self.library.backup_data(backup_dir=backup_dir)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(backup_dir))
        self.assertTrue(len(os.listdir(backup_dir)) > 0)


if __name__ == '__main__':
    unittest.main()
