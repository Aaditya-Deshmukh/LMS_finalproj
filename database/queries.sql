USE library_management;

-- 1. Catalog: list titles.
SELECT * FROM Books ORDER BY title, book_id;

-- 2. Catalog: retrieve authors and categories without joining physical copies.
SELECT b.book_id, b.title, c.category_name,
       GROUP_CONCAT(CONCAT_WS(' ', a.first_name, a.last_name) ORDER BY a.last_name SEPARATOR ', ') AS authors
FROM Books b JOIN Categories c ON c.category_id = b.category_id
LEFT JOIN BookAuthors ba ON ba.book_id = b.book_id
LEFT JOIN Authors a ON a.author_id = ba.author_id
GROUP BY b.book_id, b.title, c.category_name ORDER BY b.title;

-- 3. Catalog: search by title. Flask supplies this pattern as a bound value.
SELECT book_id, title FROM Books WHERE title LIKE '%lantern%' ORDER BY title;

-- 4. Authors: insert a new author.
-- INSERT INTO Authors (first_name, last_name, nationality) VALUES ('Mara', 'Finch', 'Canadian');

-- 5. Members: register a member.
-- INSERT INTO Members (first_name, last_name, email, phone, join_date)
-- VALUES ('Ellis', 'West', 'ellis.west@example.com', '202-555-0170', CURRENT_DATE);

-- 6. Books: insert a book and its authors in one transaction. Supply existing IDs.
-- START TRANSACTION;
-- INSERT INTO Books (title, isbn, category_id, publication_year, publisher)
-- VALUES ('The Empty Pier', '9780001000310', 1, 2024, 'Willow Quay Press');
-- INSERT INTO BookAuthors (book_id, author_id) VALUES (LAST_INSERT_ID(), 1);
-- COMMIT;

-- 7. Books: update bibliographic metadata.
-- UPDATE Books SET publisher = 'Alder Lane Press' WHERE isbn = '9780001000310';

-- 8. Members: update a phone number.
-- UPDATE Members SET phone = '202-555-0171' WHERE email = 'ellis.west@example.com';

-- 9. Members: delete an eligible record. MySQL restricts members with borrowing history.
-- DELETE FROM Members WHERE email = 'ellis.west@example.com';

-- 10. Checkout: find available copies.
SELECT bc.copy_id, bc.barcode, b.title FROM BookCopies bc JOIN Books b ON b.book_id = bc.book_id
WHERE NOT EXISTS (SELECT 1 FROM Loans l WHERE l.copy_id = bc.copy_id AND NOT l.is_returned)
ORDER BY b.title, bc.barcode;

-- 11. Circulation: all active (unreturned) loans, including overdue loans.
SELECT * FROM Loans WHERE NOT is_returned ORDER BY due_date, loan_id;

-- 12. Circulation: overdue loans only.
SELECT * FROM Loans WHERE NOT is_returned AND due_date < CURRENT_DATE ORDER BY due_date, loan_id;

-- 13. Dashboard: count titles per category, including empty categories.
SELECT c.category_name, COUNT(b.book_id) AS total
FROM Categories c LEFT JOIN Books b ON b.category_id = c.category_id
GROUP BY c.category_id, c.category_name ORDER BY total DESC, c.category_name;

-- 14. Members: count borrowing history by member.
SELECT m.member_id, m.email, COUNT(l.loan_id) AS total
FROM Members m LEFT JOIN Loans l ON l.member_id = m.member_id
GROUP BY m.member_id, m.email ORDER BY total DESC, m.email;

-- 15. Dashboard: most frequently borrowed books.
SELECT b.title, COUNT(l.loan_id) AS total
FROM Books b JOIN BookCopies bc ON bc.book_id = b.book_id JOIN Loans l ON l.copy_id = bc.copy_id
GROUP BY b.book_id, b.title ORDER BY total DESC, b.title LIMIT 5;

-- 16. Member details: borrowing history. Substitute the member ID.
SELECT l.loan_id, b.title, bc.barcode, l.borrow_date, l.due_date, l.is_returned
FROM Loans l JOIN BookCopies bc ON bc.copy_id = l.copy_id JOIN Books b ON b.book_id = bc.book_id
WHERE l.member_id = 1 ORDER BY l.borrow_date DESC, l.loan_id DESC;

-- 17. Dashboard: library and circulation totals.
SELECT (SELECT COUNT(*) FROM Books) AS titles,
       (SELECT COUNT(*) FROM BookCopies) AS copies,
       (SELECT COUNT(*) FROM Members) AS members,
       (SELECT COUNT(*) FROM BookCopies)
         - COUNT(DISTINCT CASE WHEN NOT is_returned THEN copy_id END) AS available,
       COUNT(DISTINCT CASE WHEN NOT is_returned THEN copy_id END) AS borrowed,
       COUNT(CASE WHEN NOT is_returned THEN 1 END) AS active,
       COUNT(CASE WHEN NOT is_returned AND due_date < CURRENT_DATE THEN 1 END) AS overdue,
       COUNT(CASE WHEN is_returned THEN 1 END) AS returned
FROM Loans;

-- 18. Catalog: books with multiple authors.
SELECT b.title, COUNT(ba.author_id) AS author_count
FROM Books b JOIN BookAuthors ba ON ba.book_id = b.book_id
GROUP BY b.book_id, b.title HAVING COUNT(ba.author_id) > 1 ORDER BY b.title;
