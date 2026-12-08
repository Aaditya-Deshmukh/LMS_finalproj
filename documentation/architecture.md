# Three-tier architecture

```mermaid
flowchart TD
    B[Browser] <-->|HTTP| P[Pages: HTML and Jinja2]
    P <--> A[App: Flask]
    A <--> C[Java JDBC and MySQL Connector/J]
    C <--> D[Database: MySQL]
```

| Tier | What it does |
| --- | --- |
| Presentation | Shows pages and forms in the browser. Jinja2 fills in the data. Bootstrap styles the pages. |
| Application | Flask handles requests. It checks form values and decides which SQL to run. |
| Data | MySQL stores the rows and checks the keys. Flask passes SQL and values to Java. Java uses JDBC prepared statements to run the query. |

## What happens at checkout

1. A staff member opens the checkout page.
2. Flask looks up members and available copies.
3. Jinja2 shows them in the form. It also adds a CSRF token to protect the form.
4. The staff member submits the form.
5. Flask checks the token and dates.
6. Flask starts a transaction. It locks the selected copy.
7. Flask checks that the member exists and that the copy is still available.
8. MySQL saves the loan. If a step fails, Flask rolls back the change.
9. Flask shows a message and redirects to the loan list.
10. The loan list shows the new status.

Returns, due date changes and loan corrections also lock the copy first. If two people try to check out the same copy, the second request waits for the first one. It then checks whether the copy is still available.
