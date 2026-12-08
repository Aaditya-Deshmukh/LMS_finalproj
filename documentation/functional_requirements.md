# Functional requirements

Library staff use the app in a web browser. They need a running Flask app and a MySQL database.

| Feature | Staff action | What the app does |
| --- | --- | --- |
| Dashboard | Home page visit. | Runs SELECT queries. Shows totals, recent loans and overdue loans. |
| Authors | Author name and nationality. | Lists or saves authors with SELECT, INSERT or UPDATE. Blocks a DELETE when the author is linked to a book. |
| Categories | Category name and description. | Lists or saves categories. Blocks duplicate names and blocks deletion when a category has books. |
| Search books | Title, ISBN or author search with optional filters and sorting. | Uses SELECT and LIKE to show matches. Rejects sort values outside the allowed list. |
| Add or edit a book | Book details with a category and at least one author. | Uses INSERT or UPDATE. Saves the book and its author links in one transaction. Rejects a duplicate ISBN. |
| Delete a book | Book selection and deletion confirmation. | Uses DELETE. Blocks deletion if the book has physical copies. |
| Inventory | Book and copy barcode. | Lists copies and their loan status. Can add or edit copies. Blocks duplicate barcodes and protects copies with loan history. |
| Members | Name, email, phone and join date. | Adds or updates members. Rejects duplicate emails and invalid dates. Blocks deletion if the member has a loan record. |
| Checkout | Member, copy, borrow date and due date. | Locks the copy and checks that it is available. Uses INSERT to save the loan. |
| Return | Open loan selected for return. | Uses UPDATE to mark the loan as returned. The copy becomes available again. |
| Change due date | New due date or seven-day extension. | Updates an open loan. Rejects a due date before the borrow date. |
| Correct a loan | Open loan selected and confirmed for correction. | Uses DELETE to remove that loan. The copy becomes available again. |
| Loan history | Book, member or loan list page. | Uses SELECT and JOIN to show the loan records and their status. |
| Overdue loans | Overdue filter or dashboard. | Shows open loans whose due dates have passed. |

## Other requirements

- Pages use clear labels and work with a keyboard.
- Flask checks form values before saving changes.
- SQL parameters keep typed values separate from SQL code.
- Foreign keys and unique keys help keep data valid.
- A transaction can undo changes if a step fails.
- Passwords go in the local `.env` file.
