"""
main.py
Entry point for the Library Management System.
Provides a simple text-based menu for librarians to manage
books, members, and borrowing operations.
"""

from library_system.library import Library


def print_header():
    print("=" * 32)
    print("    LIBRARY MANAGEMENT SYSTEM")
    print("=" * 32)


def print_menu():
    print("""
1. Add New Book
2. Register New Member
3. Borrow Book
4. Return Book
5. Search Books
6. View All Books
7. View All Members
8. View Overdue Books
9. Save & Exit
0. Exit Without Saving
""")


def get_input(prompt, required=True):
    """Get validated non-empty input from the user."""
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("This field is required. Please try again.")


def add_book_flow(library):
    print("\n--- Add New Book ---")
    title = get_input("Title: ")
    author = get_input("Author: ")
    isbn = get_input("ISBN: ")
    year = get_input("Year (optional): ", required=False)
    success, msg = library.add_book(title, author, isbn, year or None)
    print(msg)


def register_member_flow(library):
    print("\n--- Register New Member ---")
    name = get_input("Name: ")
    member_id = get_input("Member ID: ")
    success, msg = library.register_member(name, member_id)
    print(msg)


def borrow_book_flow(library):
    print("\n--- Borrow Book ---")
    isbn = get_input("Book ISBN: ")
    member_id = get_input("Member ID: ")
    success, msg = library.borrow_book(isbn, member_id)
    print(msg)


def return_book_flow(library):
    print("\n--- Return Book ---")
    isbn = get_input("Book ISBN: ")
    member_id = get_input("Member ID: ")
    success, msg = library.return_book(isbn, member_id)
    print(msg)


def search_books_flow(library):
    print("\nSearch books by:")
    print("1. Title\n2. Author\n3. ISBN\n4. Show all available books")
    choice = get_input("\nEnter search option: ")

    if choice == '4':
        results = library.available_books()
        print(f"\nAvailable Books ({len(results)}):")
    else:
        field_map = {'1': 'title', '2': 'author', '3': 'isbn'}
        field = field_map.get(choice)
        if not field:
            print("Invalid option.")
            return
        query = get_input(f"\nEnter {field} to search: ")
        results = library.search_books(query, field)
        print(f"\nSearch Results for '{query}':")

    print("-" * 40)
    if not results:
        print("No books found.")
    else:
        for i, book in enumerate(results, start=1):
            print(f"{i}. {book}")
    print(f"\nFound {len(results)} book(s)")


def view_all_books(library):
    print(f"\nAll Books ({len(library.books)}):")
    print("-" * 40)
    if not library.books:
        print("No books in the library yet.")
    for i, book in enumerate(library.books.values(), start=1):
        print(f"{i}. {book}")


def view_all_members(library):
    print(f"\nAll Members ({len(library.members)}):")
    print("-" * 40)
    if not library.members:
        print("No members registered yet.")
    for i, member in enumerate(library.members.values(), start=1):
        print(f"{i}. {member}")


def view_overdue_books(library):
    overdue = library.overdue_books()
    print(f"\nOverdue Books ({len(overdue)}):")
    print("-" * 40)
    if not overdue:
        print("No overdue books. 🎉")
    for i, book in enumerate(overdue, start=1):
        print(f"{i}. {book}")


def print_statistics(library):
    stats = library.get_statistics()
    print("\nLibrary Statistics:")
    print(f"- Total Books: {stats['total_books']}")
    print(f"- Available Books: {stats['available_books']}")
    print(f"- Total Members: {stats['total_members']}")
    print(f"- Books Borrowed: {stats['books_borrowed']}")
    print(f"- Overdue Books: {stats['overdue_books']}")


def main():
    library = Library(books_file='data/books.json', members_file='data/members.json')

    print_header()
    success, msg = library.load_data()
    print(msg)

    while True:
        print_menu()
        choice = get_input("Enter your choice: ")

        if choice == '1':
            add_book_flow(library)
        elif choice == '2':
            register_member_flow(library)
        elif choice == '3':
            borrow_book_flow(library)
        elif choice == '4':
            return_book_flow(library)
        elif choice == '5':
            search_books_flow(library)
        elif choice == '6':
            view_all_books(library)
        elif choice == '7':
            view_all_members(library)
        elif choice == '8':
            view_overdue_books(library)
        elif choice == '9':
            library.backup_data()
            success, msg = library.save_data()
            print(msg)
            print_statistics(library)
            print("\nGoodbye!")
            break
        elif choice == '0':
            print("\nExiting without saving. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == '__main__':
    main()
