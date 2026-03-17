# Library Management System

A command-line library management system with borrowing, returns, and fine calculation.

## Features

- Add books with title, author, ISBN, genre, year, and number of copies
- Search books by title, author, or genre
- Borrow books (tracks availability, auto sets 14-day due date)
- Return books with automatic fine calculation (KES 5/day late)
- View all active borrowings with overdue status

## Tech Stack

- Python 3
- SQLite3 (built-in)
- datetime module

## How to Run

```bash
python library.py
```

## Database Schema

**books**: id, title, author, isbn, genre, year, copies, available

**borrowings**: id, book_id, borrower_name, borrow_date, due_date, return_date

## What I Learned

- Relational database design with foreign keys
- Date arithmetic in Python
- Multi-table SQL queries (JOINs)
- Business logic (fine calculation, availability tracking)
