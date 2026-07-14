# 📚 Library Management System

A comprehensive **Library Management System** built with Python using **Object-Oriented Programming (OOP)** principles. It allows librarians to add and search books, register members, handle borrowing/returns with due dates, track overdue items, and persist all data to JSON files.

---

## 1. Project Overview

**Goal:** Model a real-world library workflow — books, members, and the borrowing relationship between them — using classes, objects, and inheritance-friendly design.

**Objectives:**
- Practice designing multiple interacting classes (`Book`, `Member`, `Library`)
- Implement constructors, instance methods, and class variables
- Add real behaviors: checkout/return, due-date + overdue tracking, borrow limits
- Persist state between runs using JSON file I/O
- Provide a usable command-line interface for a librarian
- Validate correctness with an automated unit test suite

---

## 2. Setup Instructions

**Requirements:** Python 3.8 or higher. No third-party packages are needed (standard library only).

```bash
# 1. Clone or download the project folder
cd week5-library-system

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies (none required, but this keeps the workflow standard)
pip install -r requirements.txt

# 4. (Optional) Seed the system with sample books & members for a demo
python seed_data.py

# 5. Run the application
python -m library_system.main
```

**Running the test suite:**

```bash
python -m unittest discover -s tests -v
```

---

## 3. Code Structure

```
week5-library-system/
│── library_system/
│   ├── __init__.py        # Package marker
│   ├── book.py             # Book class
│   ├── member.py           # Member class
│   ├── library.py          # Library class (manages books + members)
│   └── main.py              # CLI entry point / menu system
│── data/
│   ├── books.json          # Persisted book records
│   ├── members.json        # Persisted member records
│   └── backup/               # Timestamped backups (created on save)
│── tests/
│   ├── test_book.py
│   ├── test_member.py
│   └── test_library.py
│── seed_data.py             # Populates sample data for demos
│── requirements.txt
│── README.md
└── .gitignore
```

**Class relationships:**

```
        ┌───────────────┐
        │    Library     │
        │  (manager)     │
        └──────┬─────────┘
               │ has-many
       ┌───────┴────────┐
       ▼                ▼
  ┌─────────┐      ┌───────────┐
  │  Book   │      │  Member   │
  └─────────┘      └───────────┘
      knows              knows
   (borrowed_by)   (borrowed_books: [isbn, ...])
```

`Library` is the orchestrator: it owns dictionaries of `Book` and `Member` objects (keyed by ISBN / member ID) and coordinates the borrow/return workflow between them, so `Book` and `Member` don't need direct references to each other.

---

## 4. What I Learned

- **OOP Principles** — classes, objects, encapsulation, and how separate classes collaborate without being tightly coupled
- **Class Design** — deciding what belongs to an object's *state* (attributes) vs its *behavior* (methods)
- **Class vs Instance Data** — `Member.DEFAULT_MAX_BOOKS` is a class variable shared by all members, while `borrowed_books` is unique per instance
- **Class Relationships** — using a manager class (`Library`) to coordinate two independent classes (`Book`, `Member`)
- **Method Design** — writing methods that return `(success, message)` tuples for predictable error handling
- **Data Persistence** — serializing objects to dictionaries (`to_dict`) and rebuilding them from JSON (`from_dict` as a `classmethod`)
- **Defensive Programming** — validating input, handling missing files, and catching JSON/OS errors gracefully

---

## 5. Features

- ✅ Add, remove, and search for books (by title, author, or ISBN)
- ✅ Register and manage library members
- ✅ Borrow and return books with automatic due-date calculation
- ✅ Track overdue books and calculate days overdue
- ✅ Enforce a maximum-books-per-member borrow limit
- ✅ Save/load all data to JSON files, with timestamped backups
- ✅ User-friendly, menu-driven command-line interface
- ✅ Input validation and graceful error handling throughout
- ✅ 33 automated unit tests covering all three classes

---

## 6. Technical Details

### Book class (`book.py`)
Represents a single book. Key methods:
- `check_out(member_id, loan_period=14)` — marks the book unavailable and sets a due date `loan_period` days from now
- `return_book()` — clears borrower/due-date state, reports if it was overdue
- `is_overdue()` / `days_overdue()` — compares `due_date` against `datetime.now()`
- `to_dict()` / `from_dict()` — JSON-serialization helpers (the latter is a `classmethod` acting as an alternate constructor)

### Member class (`member.py`)
Represents a library member. Key methods:
- `can_borrow()` — checks `len(borrowed_books) < max_books`
- `borrow_book(isbn)` / `return_book(isbn)` — maintain the member's own `borrowed_books` list
- `DEFAULT_MAX_BOOKS = 5` — a **class variable** used as the default borrow limit for every member, unless overridden per-instance

### Library class (`library.py`)
The coordinating class that owns two dictionaries (`books`, `members`) keyed by ISBN and member ID for O(1) lookups. Its `borrow_book()` / `return_book()` methods validate both sides of the transaction (book availability *and* member limit) before mutating either object — this keeps `Book` and `Member` decoupled from each other.

Persistence uses plain `json.dump`/`json.load` against dictionaries built from `to_dict()`, and `backup_data()` uses `shutil.copy2` to snapshot both files with a timestamp before every save.

### Algorithms / data structures
- **Dictionaries keyed by ISBN / member_id** for O(1) add/find/remove instead of scanning lists
- **Date arithmetic** via `datetime + timedelta` for due dates, and `datetime.now() > due_date` for overdue checks
- **Case-insensitive substring search** (`query.lower() in value.lower()`) across title/author/isbn fields

---

## 7. Sample Menu

```
================================
    LIBRARY MANAGEMENT SYSTEM
================================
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

Enter your choice:
```

---

## 8. Sample Output (actual run of `python -m library_system.main`)

```
================================
    LIBRARY MANAGEMENT SYSTEM
================================
Loaded 5 books and 3 members

Enter your choice: 5

Search books by:
1. Title
2. Author
3. ISBN
4. Show all available books

Enter search option: 1
Enter title to search: python

Search Results for 'python':
----------------------------------------
1. Python Crash Course by Eric Matthes (9781593279288) - Available
2. Automate the Boring Stuff with Python by Al Sweigart (9781593275990) - Borrowed by MEM001 (OVERDUE by 3 days)
3. Fluent Python by Luciano Ramalho (9781491946008) - Available

Found 3 book(s)

Enter your choice: 8

Overdue Books (1):
----------------------------------------
1. Automate the Boring Stuff with Python by Al Sweigart (9781593275990) - Borrowed by MEM001 (OVERDUE by 3 days)

Enter your choice: 9
Data saved successfully

Library Statistics:
- Total Books: 5
- Available Books: 3
- Total Members: 3
- Books Borrowed: 2
- Overdue Books: 1

Goodbye!
```

---

## 9. Testing Evidence

The project includes **33 unit tests** across three test files, run with Python's built-in `unittest` framework.

```bash
$ python -m unittest discover -s tests -v
...
test_check_out_success (test_book.TestBook.test_check_out_success) ... ok
test_borrow_limit_enforced (test_member.TestMember.test_borrow_limit_enforced) ... ok
test_borrow_book_success (test_library.TestLibrary.test_borrow_book_success) ... ok
test_save_and_load_data (test_library.TestLibrary.test_save_and_load_data) ... ok
...
----------------------------------------------------------------------
Ran 33 tests in 0.027s

OK
```

**Coverage highlights:**
| File | What's tested |
|---|---|
| `test_book.py` | checkout/return happy paths, double-checkout rejection, overdue calculation, `to_dict`/`from_dict` roundtrip, `__str__` output |
| `test_member.py` | borrow/return, duplicate-borrow rejection, max-borrow-limit enforcement, serialization roundtrip |
| `test_library.py` | add/remove/search books, duplicate rejection, borrow/return end-to-end via `Library`, statistics accuracy, JSON save/load roundtrip, backup creation |

---

## 10. Possible Future Enhancements

- Add fine calculation (e.g. $0.50/day overdue) as a method on `Book`
- Add `Vehicle → Car / Motorcycle`-style inheritance by introducing an `EBook` subclass of `Book` with a `download_link` attribute
- Wrap the CLI in a simple `tkinter` or web (Flask) front end
- Add member email + automatic overdue-reminder generation
