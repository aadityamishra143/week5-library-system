"""
library.py
Defines the Library class, which manages the collection of books and
members, handles borrowing/returning, searching, and JSON persistence.
"""

import json
import os
import shutil
from datetime import datetime

from .book import Book
from .member import Member


class Library:
    """Manages books, members, and all borrowing operations."""

    def __init__(self, books_file='data/books.json', members_file='data/members.json'):
        self.books = {}      # isbn -> Book
        self.members = {}    # member_id -> Member
        self.books_file = books_file
        self.members_file = members_file

    # ------------------------------------------------------------------
    # Book management
    # ------------------------------------------------------------------
    def add_book(self, title, author, isbn, year=None):
        """Add a new book to the library."""
        if isbn in self.books:
            return False, "A book with this ISBN already exists"
        self.books[isbn] = Book(title, author, isbn, year)
        return True, f"Added '{title}' to the library"

    def remove_book(self, isbn):
        """Remove a book from the library by ISBN."""
        if isbn not in self.books:
            return False, "Book not found"
        if not self.books[isbn].available:
            return False, "Cannot remove a book that is currently borrowed"
        del self.books[isbn]
        return True, "Book removed successfully"

    def find_book(self, isbn):
        """Return the Book object for a given ISBN, or None."""
        return self.books.get(isbn)

    def search_books(self, query, field='title'):
        """Search books by title, author, or isbn (case-insensitive, partial match)."""
        query = query.lower().strip()
        results = []
        for book in self.books.values():
            value = getattr(book, field, '')
            if value and query in str(value).lower():
                results.append(book)
        return results

    def available_books(self):
        """Return a list of all currently available books."""
        return [b for b in self.books.values() if b.available]

    def overdue_books(self):
        """Return a list of all currently overdue books."""
        return [b for b in self.books.values() if b.is_overdue()]

    # ------------------------------------------------------------------
    # Member management
    # ------------------------------------------------------------------
    def register_member(self, name, member_id, max_books=None):
        """Register a new library member."""
        if member_id in self.members:
            return False, "A member with this ID already exists"
        self.members[member_id] = Member(name, member_id, max_books)
        return True, f"Registered new member: {name}"

    def find_member(self, member_id):
        """Return the Member object for a given member_id, or None."""
        return self.members.get(member_id)

    # ------------------------------------------------------------------
    # Borrowing / returning (ties Book + Member together)
    # ------------------------------------------------------------------
    def borrow_book(self, isbn, member_id, loan_period=14):
        """Handle the full borrow workflow: validates member & book, then links them."""
        book = self.find_book(isbn)
        member = self.find_member(member_id)

        if not book:
            return False, "Book not found"
        if not member:
            return False, "Member not found"
        if not book.available:
            return False, "Book is currently unavailable"
        if not member.can_borrow():
            return False, f"{member.name} has reached the max borrow limit ({member.max_books})"

        success, msg = book.check_out(member_id, loan_period)
        if not success:
            return False, msg

        member.borrow_book(isbn)
        return True, msg

    def return_book(self, isbn, member_id):
        """Handle the full return workflow, including overdue reporting."""
        book = self.find_book(isbn)
        member = self.find_member(member_id)

        if not book:
            return False, "Book not found"
        if not member:
            return False, "Member not found"

        overdue_days = book.days_overdue()
        success, msg = book.return_book()
        if not success:
            return False, msg

        member.return_book(isbn)

        if overdue_days > 0:
            msg += f" | Was overdue by {overdue_days} day(s)"
        return True, msg

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    def get_statistics(self):
        """Return a dictionary of overall library statistics."""
        total_books = len(self.books)
        available = len(self.available_books())
        borrowed = total_books - available
        overdue = len(self.overdue_books())
        return {
            'total_books': total_books,
            'available_books': available,
            'total_members': len(self.members),
            'books_borrowed': borrowed,
            'overdue_books': overdue,
        }

    # ------------------------------------------------------------------
    # Persistence: save / load to JSON, with backups
    # ------------------------------------------------------------------
    def save_data(self):
        """Save books and members to their respective JSON files."""
        try:
            os.makedirs(os.path.dirname(self.books_file) or '.', exist_ok=True)
            os.makedirs(os.path.dirname(self.members_file) or '.', exist_ok=True)

            with open(self.books_file, 'w', encoding='utf-8') as f:
                json.dump([b.to_dict() for b in self.books.values()], f, indent=2)

            with open(self.members_file, 'w', encoding='utf-8') as f:
                json.dump([m.to_dict() for m in self.members.values()], f, indent=2)

            return True, "Data saved successfully"
        except (OSError, TypeError) as e:
            return False, f"Error saving data: {e}"

    def load_data(self):
        """Load books and members from their respective JSON files, if they exist."""
        books_loaded, members_loaded = 0, 0
        try:
            if os.path.exists(self.books_file):
                with open(self.books_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        book = Book.from_dict(item)
                        self.books[book.isbn] = book
                    books_loaded = len(data)

            if os.path.exists(self.members_file):
                with open(self.members_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        member = Member.from_dict(item)
                        self.members[member.member_id] = member
                    members_loaded = len(data)

            return True, f"Loaded {books_loaded} books and {members_loaded} members"
        except (OSError, json.JSONDecodeError) as e:
            return False, f"Error loading data: {e}"

    def backup_data(self, backup_dir='data/backup'):
        """Create timestamped backup copies of the current data files."""
        try:
            os.makedirs(backup_dir, exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            if os.path.exists(self.books_file):
                shutil.copy2(
                    self.books_file,
                    os.path.join(backup_dir, f'books_{timestamp}.json')
                )
            if os.path.exists(self.members_file):
                shutil.copy2(
                    self.members_file,
                    os.path.join(backup_dir, f'members_{timestamp}.json')
                )
            return True, f"Backup created with timestamp {timestamp}"
        except OSError as e:
            return False, f"Error creating backup: {e}"
