# Boyce-Codd Normal Form

A table meets BCNF when the left side of every nontrivial dependency can identify a row. That makes it a superkey. For example, an ISBN determines the title and publisher because an ISBN identifies one book edition.

| Relation | Primary key | Candidate keys | Relevant nontrivial functional dependencies |
| --- | --- | --- | --- |
| Authors | author_id | author_id | author_id → first_name, last_name, nationality |
| Categories | category_id | category_id, category_name | Each candidate key determines the other key and description. |
| Books | book_id | book_id, isbn | Each candidate key determines the other key, category_id, title, publication_year and publisher. |
| BookAuthors | (book_id, author_id) | (book_id, author_id) | No nontrivial dependencies under the many-to-many rule. Neither field determines the other. |
| BookCopies | copy_id | copy_id, barcode | Each candidate key determines the other key and book_id. |
| Members | member_id | member_id, email | Each candidate key determines the other key, first_name, last_name, phone and join_date. |
| Loans | loan_id | loan_id | loan_id → copy_id, member_id, borrow_date, due_date, is_returned |

Each key that determines other fields can identify a row. BookAuthors has only the two parts of its key. One part alone cannot tell us the other. Under these rules all seven tables meet BCNF.

## Assumptions

- Author names can repeat. Two authors with the same name can have different nationalities.
- A title can have multiple editions. Each ISBN identifies a particular edition. Publisher alone cannot determine a category.
- A category name is unique. Categories may be created before books are assigned.
- Member email identifies a single member. Names and phone numbers may be shared.
- A barcode uniquely identifies a physical copy. A book may have many copies.
- A copy can be borrowed more than once. Changing the due date does not change the borrow date.

## Anomalies avoided

- A category or author name change affects one row.
- Staff can add an author, category or member on its own. They can also add a book before getting a copy.
- Removing the last copy leaves the book's details in the catalog.
- Book details are stored once per ISBN. Author details are stored once per author.
- The app checks loans when it shows whether a copy is available.
