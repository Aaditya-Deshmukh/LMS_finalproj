USE library_management;

SHOW TABLES;

SELECT 'Authors' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM Authors
UNION ALL
SELECT 'Categories' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM Categories
UNION ALL
SELECT 'Books' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM Books
UNION ALL
SELECT 'BookAuthors' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM BookAuthors
UNION ALL
SELECT 'BookCopies' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM BookCopies
UNION ALL
SELECT 'Members' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM Members
UNION ALL
SELECT 'Loans' AS table_name, COUNT(*) AS row_count, COUNT(*) >= 15 AS meets_minimum FROM Loans;

-- Expect zero rows.
SELECT TABLE_NAME, COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE() AND IS_NULLABLE = 'YES';

-- Inspect declared primary, unique and foreign keys.
SELECT TABLE_NAME, CONSTRAINT_NAME, CONSTRAINT_TYPE
FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, CONSTRAINT_TYPE, CONSTRAINT_NAME;

-- Expect zero orphan counts.
SELECT 'Books.category_id' AS relationship, COUNT(*) AS orphans
FROM Books b LEFT JOIN Categories c ON c.category_id = b.category_id WHERE c.category_id IS NULL
UNION ALL SELECT 'BookAuthors.book_id', COUNT(*) FROM BookAuthors x
LEFT JOIN Books b ON b.book_id = x.book_id WHERE b.book_id IS NULL
UNION ALL SELECT 'BookAuthors.author_id', COUNT(*) FROM BookAuthors x
LEFT JOIN Authors a ON a.author_id = x.author_id WHERE a.author_id IS NULL
UNION ALL SELECT 'BookCopies.book_id', COUNT(*) FROM BookCopies x
LEFT JOIN Books b ON b.book_id = x.book_id WHERE b.book_id IS NULL
UNION ALL SELECT 'Loans.copy_id', COUNT(*) FROM Loans l
LEFT JOIN BookCopies x ON x.copy_id = l.copy_id WHERE x.copy_id IS NULL
UNION ALL SELECT 'Loans.member_id', COUNT(*) FROM Loans l
LEFT JOIN Members m ON m.member_id = l.member_id WHERE m.member_id IS NULL;

-- Expect zero rows for duplicate active loans and invalid dates.
SELECT copy_id, COUNT(*) AS active_count FROM Loans WHERE is_returned = FALSE
GROUP BY copy_id HAVING COUNT(*) > 1;
SELECT l.loan_id FROM Loans l JOIN Members m ON m.member_id = l.member_id
WHERE l.due_date < l.borrow_date OR l.borrow_date < m.join_date OR l.borrow_date > CURRENT_DATE;

-- Expect all three counts to be positive immediately after seeding.
SELECT COUNT(CASE WHEN is_returned = FALSE AND due_date >= CURRENT_DATE THEN 1 END) AS active,
       COUNT(CASE WHEN is_returned = FALSE AND due_date < CURRENT_DATE THEN 1 END) AS overdue,
       COUNT(CASE WHEN is_returned = TRUE THEN 1 END) AS returned
FROM Loans;
