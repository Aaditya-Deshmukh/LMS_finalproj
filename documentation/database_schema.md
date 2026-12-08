# Database schema

The database has seven tables. They use InnoDB and `utf8mb4`. Every column requires a value. MySQL makes new IDs for integer primary keys. [SQL schema](../database/create_schema.sql)

| Relation | Columns and types | Keys and validation |
| --- | --- | --- |
| Authors | author_id INT, first_name VARCHAR(100), last_name VARCHAR(100), nationality VARCHAR(100) | PK author_id |
| Categories | category_id INT, category_name VARCHAR(100), description VARCHAR(255) | PK category_id, unique category_name |
| Books | book_id INT, category_id INT, isbn VARCHAR(13), title VARCHAR(255), publication_year INT, publisher VARCHAR(150) | PK book_id, FK category_id, unique isbn, publication_year > 0 |
| BookAuthors | book_id INT, author_id INT | Composite PK (book_id, author_id), two FKs |
| BookCopies | copy_id INT, book_id INT, barcode VARCHAR(50) | PK copy_id, FK book_id, unique barcode |
| Members | member_id INT, first_name VARCHAR(100), last_name VARCHAR(100), email VARCHAR(150), phone VARCHAR(20), join_date DATE | PK member_id, unique email |
| Loans | loan_id INT, copy_id INT, member_id INT, borrow_date DATE, due_date DATE, is_returned BOOLEAN | PK loan_id, two FKs, due_date >= borrow_date, is_returned in (0,1), default FALSE |

| Child field | Parent field | On parent delete |
| --- | --- | --- |
| Books.category_id | Categories.category_id | Restrict |
| BookAuthors.book_id | Books.book_id | Cascade |
| BookAuthors.author_id | Authors.author_id | Restrict |
| BookCopies.book_id | Books.book_id | Restrict |
| Loans.copy_id | BookCopies.copy_id | Restrict |
| Loans.member_id | Members.member_id | Restrict |

Each foreign key points to one parent row. A parent can have many child rows. If a parent key changes, MySQL updates the matching foreign keys. The app requires at least one author for a book. BookAuthors lets a book have several authors and lets an author have several books.

A copy is available when it has no open loan. A loan is overdue when it is open and its due date is before today. During checkout the app locks the copy so two staff members cannot check it out at the same time. The borrow date must be on or after the member's join date. The due date can be the same as the borrow date.

[BCNF analysis](normalization.md)
