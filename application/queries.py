# Each form has a matching SQL statement. The connector fills in the named values.
INSERT_RECORD = {
    "authors": """
        INSERT INTO Authors (first_name, last_name, nationality)
        VALUES (%(first_name)s, %(last_name)s, %(nationality)s)
    """,
    "categories": """
        INSERT INTO Categories (category_name, description)
        VALUES (%(category_name)s, %(description)s)
    """,
    "books": """
        INSERT INTO Books (title, isbn, category_id, publication_year, publisher)
        VALUES (%(title)s, %(isbn)s, %(category_id)s, %(publication_year)s, %(publisher)s)
    """,
    "inventory": """
        INSERT INTO BookCopies (book_id, barcode)
        VALUES (%(book_id)s, %(barcode)s)
    """,
    "members": """
        INSERT INTO Members (first_name, last_name, email, phone, join_date)
        VALUES (%(first_name)s, %(last_name)s, %(email)s, %(phone)s, %(join_date)s)
    """,
}

UPDATE_RECORD = {
    "authors": """
        UPDATE Authors SET first_name = %(first_name)s, last_name = %(last_name)s,
                           nationality = %(nationality)s
        WHERE author_id = %(record_id)s
    """,
    "categories": """
        UPDATE Categories SET category_name = %(category_name)s, description = %(description)s
        WHERE category_id = %(record_id)s
    """,
    "books": """
        UPDATE Books SET title = %(title)s, isbn = %(isbn)s, category_id = %(category_id)s,
                         publication_year = %(publication_year)s, publisher = %(publisher)s
        WHERE book_id = %(record_id)s
    """,
    "inventory": """
        UPDATE BookCopies SET book_id = %(book_id)s, barcode = %(barcode)s
        WHERE copy_id = %(record_id)s
    """,
    "members": """
        UPDATE Members SET first_name = %(first_name)s, last_name = %(last_name)s,
                           email = %(email)s, phone = %(phone)s, join_date = %(join_date)s
        WHERE member_id = %(record_id)s
    """,
}

# Shared SELECT statements.
BOOKS = """
SELECT b.*, c.category_name,
       COALESCE(a.authors, '') AS authors,
       COALESCE(i.total, 0) AS total, COALESCE(i.available, 0) AS available
FROM Books b
JOIN Categories c ON c.category_id = b.category_id
LEFT JOIN (
    SELECT ba.book_id,
           GROUP_CONCAT(CONCAT_WS(' ', a.first_name, a.last_name)
                        ORDER BY a.last_name, a.first_name SEPARATOR ', ') AS authors
    FROM BookAuthors ba JOIN Authors a ON a.author_id = ba.author_id
    GROUP BY ba.book_id
) a ON a.book_id = b.book_id
LEFT JOIN (
    SELECT bc.book_id, COUNT(*) AS total,
           SUM(NOT EXISTS (SELECT 1 FROM Loans l
                           WHERE l.copy_id = bc.copy_id AND l.is_returned = FALSE)) AS available
    FROM BookCopies bc GROUP BY bc.book_id
) i ON i.book_id = b.book_id
"""

COPIES = """
SELECT bc.*, b.title, b.isbn, l.due_date,
       CASE WHEN l.loan_id IS NULL THEN 'Available' ELSE 'Borrowed' END AS status,
       CONCAT_WS(' ', m.first_name, m.last_name) AS borrower
FROM BookCopies bc JOIN Books b ON b.book_id = bc.book_id
LEFT JOIN Loans l ON l.loan_id = (
    SELECT MIN(al.loan_id) FROM Loans al WHERE al.copy_id = bc.copy_id AND al.is_returned = FALSE
)
LEFT JOIN Members m ON m.member_id = l.member_id
"""

LOANS = """
SELECT l.*, b.title, bc.barcode, CONCAT_WS(' ', m.first_name, m.last_name) AS member,
       CASE WHEN l.is_returned THEN 'Returned'
            WHEN l.due_date < CURRENT_DATE THEN 'Overdue' ELSE 'Active' END AS status
FROM Loans l JOIN BookCopies bc ON bc.copy_id = l.copy_id
JOIN Books b ON b.book_id = bc.book_id
JOIN Members m ON m.member_id = l.member_id
"""
