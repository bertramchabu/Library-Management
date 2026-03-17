import sqlite3
from datetime import datetime, timedelta

DB_FILE = "library.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, author TEXT NOT NULL,
        isbn TEXT, genre TEXT, year INTEGER,
        copies INTEGER DEFAULT 1, available INTEGER DEFAULT 1
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS borrowings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER, borrower_name TEXT NOT NULL,
        borrow_date TEXT NOT NULL, due_date TEXT NOT NULL,
        return_date TEXT,
        FOREIGN KEY (book_id) REFERENCES books(id)
    )""")
    conn.commit()
    conn.close()

def add_book(title, author, isbn='', genre='', year=None, copies=1):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO books (title, author, isbn, genre, year, copies, available) VALUES (?,?,?,?,?,?,?)",
              (title, author, isbn, genre, year, copies, copies))
    conn.commit(); conn.close()
    print(f"Book '{title}' by {author} added.")

def list_books(search=None):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    if search:
        c.execute("SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR genre LIKE ?",
                  (f"%{search}%",)*3)
    else:
        c.execute("SELECT * FROM books ORDER BY title")
    rows = c.fetchall()
    conn.close()
    if not rows: print("No books found."); return
    print(f"\n{'ID':<5}{'Title':<30}{'Author':<22}{'Genre':<15}{'Year':<7}{'Avail/Total'}")
    print("-"*85)
    for r in rows:
        print(f"{r[0]:<5}{r[1][:28]:<30}{r[2][:20]:<22}{(r[4] or ''):<15}{str(r[5] or ''):<7}{r[7]}/{r[6]}")

def borrow_book(book_id, borrower_name):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT title, available FROM books WHERE id=?", (book_id,))
    row = c.fetchone()
    if not row: print("Book not found."); conn.close(); return
    if row[1] <= 0: print(f"Sorry, '{row[0]}' is not available."); conn.close(); return
    borrow_date = datetime.now().strftime("%Y-%m-%d")
    due_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
    c.execute("INSERT INTO borrowings (book_id, borrower_name, borrow_date, due_date) VALUES (?,?,?,?)",
              (book_id, borrower_name, borrow_date, due_date))
    c.execute("UPDATE books SET available = available - 1 WHERE id=?", (book_id,))
    conn.commit(); conn.close()
    print(f"'{row[0]}' borrowed by {borrower_name}. Due: {due_date}")

def return_book(borrowing_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""SELECT b.title, br.due_date, br.return_date, br.book_id
                 FROM borrowings br JOIN books b ON b.id=br.book_id
                 WHERE br.id=?""", (borrowing_id,))
    row = c.fetchone()
    if not row: print("Borrowing record not found."); conn.close(); return
    if row[2]: print("This book was already returned."); conn.close(); return
    return_date = datetime.now().strftime("%Y-%m-%d")
    c.execute("UPDATE borrowings SET return_date=? WHERE id=?", (return_date, borrowing_id))
    c.execute("UPDATE books SET available = available + 1 WHERE id=?", (row[3],))
    conn.commit(); conn.close()
    due = datetime.strptime(row[1], "%Y-%m-%d")
    today = datetime.now()
    if today > due:
        days_late = (today - due).days
        fine = days_late * 5
        print(f"Book returned {days_late} day(s) late. Fine: KES {fine}")
    else:
        print(f"'{row[0]}' returned successfully. No fines.")

def active_borrowings():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""SELECT br.id, b.title, br.borrower_name, br.borrow_date, br.due_date
                 FROM borrowings br JOIN books b ON b.id=br.book_id
                 WHERE br.return_date IS NULL ORDER BY br.due_date""")
    rows = c.fetchall()
    conn.close()
    if not rows: print("No active borrowings."); return
    today = datetime.now().strftime("%Y-%m-%d")
    print(f"\n{'ID':<5}{'Book':<28}{'Borrower':<20}{'Borrowed':<12}{'Due':<12}{'Status'}")
    print("-"*85)
    for r in rows:
        status = "OVERDUE" if r[4] < today else "On time"
        print(f"{r[0]:<5}{r[1][:26]:<28}{r[2]:<20}{r[3]:<12}{r[4]:<12}{status}")

def main():
    init_db()
    while True:
        print("\n===== Library Management System =====")
        print("1. Add Book")
        print("2. List / Search Books")
        print("3. Borrow Book")
        print("4. Return Book")
        print("5. Active Borrowings")
        print("6. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            title = input("Title: ").strip()
            author = input("Author: ").strip()
            isbn = input("ISBN (optional): ").strip()
            genre = input("Genre (optional): ").strip()
            year_str = input("Year (optional): ").strip()
            year = int(year_str) if year_str.isdigit() else None
            copies_str = input("Number of copies [1]: ").strip()
            copies = int(copies_str) if copies_str.isdigit() else 1
            add_book(title, author, isbn, genre, year, copies)

        elif choice == "2":
            query = input("Search (blank=all): ").strip() or None
            list_books(query)

        elif choice == "3":
            list_books()
            try:
                bid = int(input("Book ID to borrow: "))
                name = input("Borrower name: ").strip()
                borrow_book(bid, name)
            except ValueError:
                print("Invalid ID.")

        elif choice == "4":
            active_borrowings()
            try:
                rid = int(input("Borrowing ID to return: "))
                return_book(rid)
            except ValueError:
                print("Invalid ID.")

        elif choice == "5":
            active_borrowings()

        elif choice == "6":
            print("Goodbye!"); break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()
