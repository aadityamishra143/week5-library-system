"""
member.py
Defines the Member class used to represent a library member.
"""

from datetime import datetime


class Member:
    """Represents a library member who can borrow books."""

    # Class variable: default maximum books any member may borrow at once
    DEFAULT_MAX_BOOKS = 5

    def __init__(self, name, member_id, max_books=None):
        self.name = name
        self.member_id = member_id
        self.borrowed_books = []  # list of ISBNs currently borrowed
        self.max_books = max_books if max_books is not None else Member.DEFAULT_MAX_BOOKS
        self.date_joined = datetime.now().strftime('%Y-%m-%d')

    # ------------------------------------------------------------------
    # Core behaviors
    # ------------------------------------------------------------------
    def can_borrow(self):
        """Check if the member is under their borrowing limit."""
        return len(self.borrowed_books) < self.max_books

    def borrow_book(self, isbn):
        """Add a book (by ISBN) to this member's borrowed list.

        Returns:
            tuple(bool, str): success flag and a status message.
        """
        if not self.can_borrow():
            return False, f"{self.name} has reached the max borrow limit ({self.max_books})"
        if isbn in self.borrowed_books:
            return False, f"{self.name} has already borrowed this book"

        self.borrowed_books.append(isbn)
        return True, f"{self.name} successfully borrowed the book"

    def return_book(self, isbn):
        """Remove a book (by ISBN) from this member's borrowed list.

        Returns:
            tuple(bool, str): success flag and a status message.
        """
        if isbn not in self.borrowed_books:
            return False, f"{self.name} did not borrow this book"

        self.borrowed_books.remove(isbn)
        return True, f"{self.name} successfully returned the book"

    def books_count(self):
        """Return the number of books currently borrowed."""
        return len(self.borrowed_books)

    # ------------------------------------------------------------------
    # Serialization helpers
    # ------------------------------------------------------------------
    def to_dict(self):
        return {
            'name': self.name,
            'member_id': self.member_id,
            'borrowed_books': self.borrowed_books,
            'max_books': self.max_books,
            'date_joined': self.date_joined,
        }

    @classmethod
    def from_dict(cls, data):
        member = cls(
            name=data['name'],
            member_id=data['member_id'],
            max_books=data.get('max_books', Member.DEFAULT_MAX_BOOKS),
        )
        member.borrowed_books = data.get('borrowed_books', [])
        member.date_joined = data.get('date_joined', datetime.now().strftime('%Y-%m-%d'))
        return member

    def __str__(self):
        return (f"{self.name} (ID: {self.member_id}) - "
                f"{self.books_count()}/{self.max_books} books borrowed")

    def __repr__(self):
        return f"Member(name={self.name!r}, member_id={self.member_id!r})"
