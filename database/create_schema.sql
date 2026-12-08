CREATE DATABASE IF NOT EXISTS library_management
    DEFAULT CHARACTER SET utf8mb4;

USE library_management;

-- Authors stores the people credited with writing books.
CREATE TABLE IF NOT EXISTS Authors (
    author_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    nationality VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;

-- Categories stores the classifications assigned to books.
CREATE TABLE IF NOT EXISTS Categories (
    category_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;

-- Books stores bibliographic information for each ISBN.
CREATE TABLE IF NOT EXISTS Books (
    book_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    isbn VARCHAR(13) NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    publication_year INT NOT NULL,
    publisher VARCHAR(150) NOT NULL,
    CONSTRAINT chk_books_publication_year CHECK (publication_year > 0),
    CONSTRAINT fk_books_category FOREIGN KEY (category_id)
        REFERENCES Categories (category_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;

-- BookAuthors links books to their authors.
CREATE TABLE IF NOT EXISTS BookAuthors (
    book_id INT NOT NULL,
    author_id INT NOT NULL,
    PRIMARY KEY (book_id, author_id),
    CONSTRAINT fk_book_authors_book FOREIGN KEY (book_id)
        REFERENCES Books (book_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_book_authors_author FOREIGN KEY (author_id)
        REFERENCES Authors (author_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;

-- BookCopies identifies individual physical copies by barcode.
CREATE TABLE IF NOT EXISTS BookCopies (
    copy_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    barcode VARCHAR(50) NOT NULL UNIQUE,
    CONSTRAINT fk_book_copies_book FOREIGN KEY (book_id)
        REFERENCES Books (book_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;

-- Members stores borrower information.
CREATE TABLE IF NOT EXISTS Members (
    member_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    join_date DATE NOT NULL
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;

-- Loans records borrowing history for physical copies and members.
CREATE TABLE IF NOT EXISTS Loans (
    loan_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    copy_id INT NOT NULL,
    member_id INT NOT NULL,
    borrow_date DATE NOT NULL,
    due_date DATE NOT NULL,
    is_returned BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT chk_loans_dates CHECK (due_date >= borrow_date),
    CONSTRAINT chk_loans_is_returned CHECK (is_returned IN (0, 1)),
    CONSTRAINT fk_loans_copy FOREIGN KEY (copy_id)
        REFERENCES BookCopies (copy_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id)
        REFERENCES Members (member_id) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARACTER SET=utf8mb4;
