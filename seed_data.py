"""
seed_data.py
One-off script to populate data/books.json and data/members.json
with sample records so the system has something to demo/search on.
Run this once before demoing main.py or taking screenshots.
"""

from library_system.library import Library

def main():
    library = Library(books_file='data/books.json', members_file='data/members.json')

    sample_books = [
        ("Python Crash Course", "Eric Matthes", "9781593279288", 2019),
        ("Automate the Boring Stuff with Python", "Al Sweigart", "9781593275990", 2015),
        ("Fluent Python", "Luciano Ramalho", "9781491946008", 2022),
        ("Clean Code", "Robert C. Martin", "9780132350884", 2008),
        ("The Pragmatic Programmer", "Andrew Hunt", "9780135957059", 2019),
    ]
    for title, author, isbn, year in sample_books:
        library.add_book(title, author, isbn, year)

    sample_members = [
        ("John Doe", "MEM001"),
        ("Jane Smith", "MEM002"),
        ("Alice Johnson", "MEM003"),
    ]
    for name, member_id in sample_members:
        library.register_member(name, member_id)

    # Simulate a couple of borrow operations
    library.borrow_book("9781593275990", "MEM001", loan_period=-3)  # overdue on purpose
    library.borrow_book("9780132350884", "MEM002")

    success, msg = library.save_data()
    print(msg)
    print("Sample data seeded successfully.")


if __name__ == '__main__':
    main()
