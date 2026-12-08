# Testing

## Results

The Java code connected to MySQL 8.0.46 using JDBC and MySQL Connector/J. The database queries ran through JDBC prepared statements.

All eight tests passed. The three MySQL tests checked the sample tables, author changes, and checkout and return. A second checkout of the same copy was blocked. The MySQL tests used a separate database named `library_management_verification_test` and removed the temporary rows they created.

Ten pages opened with real data. The database had 15 rows in each of its seven tables and no nullable columns. Two simultaneous JDBC checkout requests for the same copy produced exactly one loan.
