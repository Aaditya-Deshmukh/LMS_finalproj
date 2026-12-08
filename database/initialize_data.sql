USE library_management;

-- The first demo member is the marker. On an unmarked database, require
-- empty tables so explicit seed IDs can never overwrite existing records.
-- The names and titles were generated using AI, but the code blocks were done by me.
DELIMITER //
CREATE PROCEDURE load_library_course_demo()
seed: BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
    IF EXISTS (SELECT 1 FROM Members WHERE email = 'demo.member01@example.com') THEN
        ROLLBACK;
        SELECT 'Demo seed marker already present; no changes made.' AS result;
        LEAVE seed;
    END IF;

    IF EXISTS (SELECT 1 FROM Authors) OR EXISTS (SELECT 1 FROM Categories)
        OR EXISTS (SELECT 1 FROM Books) OR EXISTS (SELECT 1 FROM BookAuthors)
        OR EXISTS (SELECT 1 FROM BookCopies) OR EXISTS (SELECT 1 FROM Members)
        OR EXISTS (SELECT 1 FROM Loans) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Seed requires empty tables when the demo marker is absent.';
    END IF;

    INSERT INTO Authors (author_id, first_name, last_name, nationality) VALUES
        (1, 'Amara', 'Vale', 'Canadian'),
        (2, 'Theo', 'Ashford', 'British'),
        (3, 'Leila', 'Haddad', 'Lebanese'),
        (4, 'Niko', 'Sato', 'Japanese'),
        (5, 'Clara', 'Beaumont', 'French'),
        (6, 'Emil', 'Lind', 'Swedish'),
        (7, 'Isabel', 'Costa', 'Portuguese'),
        (8, 'Ravi', 'Menon', 'Indian'),
        (9, 'Ada', 'Okafor', 'Nigerian'),
        (10, 'Milo', 'Reed', 'American'),
        (11, 'Sofia', 'Leoni', 'Italian'),
        (12, 'Linh', 'Nguyen', 'Vietnamese'),
        (13, 'Samira', 'Darzi', 'Iranian'),
        (14, 'Jonas', 'Keller', 'German'),
        (15, 'Elena', 'Varga', 'Hungarian');
    INSERT INTO Categories (category_id, category_name, description) VALUES
        (1, 'Literary Fiction', 'Character-driven novels'),
        (2, 'Mystery', 'Crime and investigation'),
        (3, 'Science Fiction', 'Speculative science and futures'),
        (4, 'Fantasy', 'Imagined worlds and magic'),
        (5, 'History', 'Studies of the past'),
        (6, 'Biography', 'Accounts of individual lives'),
        (7, 'Nature', 'Plants, animals, and habitats'),
        (8, 'Technology', 'Design and practical technology'),
        (9, 'Travel', 'Journeys and places'),
        (10, 'Essays', 'Short works of nonfiction'),
        (11, 'Poetry', 'Verse collections'),
        (12, 'Art', 'Visual art and practice'),
        (13, 'Music', 'Music and listening'),
        (14, 'Science', 'Scientific ideas and discovery'),
        (15, 'Community Studies', 'Local institutions and communities');
    INSERT INTO Books (book_id, category_id, isbn, title, publication_year, publisher) VALUES
        (1, 1, '9780001000018', 'A Room Above the Bakery', 1994, 'Willow Quay Press'),
        (2, 2, '9780001000025', 'The Clockmaker''s Witness', 1995, 'Juniper House Books'),
        (3, 3, '9780001000032', 'Signals from Kepler Bay', 1996, 'North Pier Editions'),
        (4, 4, '9780001000049', 'The Lantern and the Cedar', 1997, 'Copper Finch Publishing'),
        (5, 5, '9780001000056', 'The Port Before the Railway', 1998, 'Alder Lane Press'),
        (6, 6, '9780001000063', 'A Cartographer''s Winter', 1999, 'Willow Quay Press'),
        (7, 7, '9780001000070', 'Moths by Lamplight', 2000, 'Juniper House Books'),
        (8, 8, '9780001000087', 'Designing Quiet Machines', 2001, 'North Pier Editions'),
        (9, 9, '9780001000094', 'The Last Ferry to Orla', 2002, 'Copper Finch Publishing'),
        (10, 10, '9780001000100', 'Notes from a Public Bench', 2003, 'Alder Lane Press'),
        (11, 11, '9780001000117', 'Small Hours and Other Poems', 2004, 'Willow Quay Press'),
        (12, 12, '9780001000124', 'Blue Pigment in the Workshop', 2005, 'Juniper House Books'),
        (13, 13, '9780001000131', 'In the Key of Rain', 2006, 'North Pier Editions'),
        (14, 14, '9780001000148', 'What a River Carries', 2007, 'Copper Finch Publishing'),
        (15, 15, '9780001000155', 'The Neighbors of Linden Court', 2008, 'Alder Lane Press');
    INSERT INTO BookAuthors (book_id, author_id) VALUES
        (1, 1),
        (2, 2),
        (3, 3),
        (4, 4),
        (5, 5),
        (6, 6),
        (7, 7),
        (8, 8),
        (9, 9),
        (10, 10),
        (11, 11),
        (12, 12),
        (13, 13),
        (14, 14),
        (15, 15);
    INSERT INTO BookCopies (copy_id, book_id, barcode) VALUES
        (1, 1, 'DEMO-0001'),
        (2, 1, 'DEMO-0002'),
        (3, 2, 'DEMO-0003'),
        (4, 3, 'DEMO-0004'),
        (5, 4, 'DEMO-0005'),
        (6, 5, 'DEMO-0006'),
        (7, 6, 'DEMO-0007'),
        (8, 7, 'DEMO-0008'),
        (9, 8, 'DEMO-0009'),
        (10, 9, 'DEMO-0010'),
        (11, 10, 'DEMO-0011'),
        (12, 11, 'DEMO-0012'),
        (13, 12, 'DEMO-0013'),
        (14, 13, 'DEMO-0014'),
        (15, 14, 'DEMO-0015');
    INSERT INTO Members (member_id, first_name, last_name, email, phone, join_date) VALUES
        (1, 'Avery', 'Lin', 'demo.member01@example.com', '202-555-0101', CURRENT_DATE - INTERVAL 85 DAY),
        (2, 'Jordan', 'Bell', 'demo.member02@example.com', '202-555-0102', CURRENT_DATE - INTERVAL 86 DAY),
        (3, 'Taylor', 'Quinn', 'demo.member03@example.com', '202-555-0103', CURRENT_DATE - INTERVAL 87 DAY),
        (4, 'Morgan', 'Hill', 'demo.member04@example.com', '202-555-0104', CURRENT_DATE - INTERVAL 88 DAY),
        (5, 'Jamie', 'Reyes', 'demo.member05@example.com', '202-555-0105', CURRENT_DATE - INTERVAL 89 DAY),
        (6, 'Reese', 'Chen', 'demo.member06@example.com', '202-555-0106', CURRENT_DATE - INTERVAL 90 DAY),
        (7, 'Cameron', 'Shaw', 'demo.member07@example.com', '202-555-0107', CURRENT_DATE - INTERVAL 91 DAY),
        (8, 'Riley', 'Patel', 'demo.member08@example.com', '202-555-0108', CURRENT_DATE - INTERVAL 92 DAY),
        (9, 'Casey', 'Wu', 'demo.member09@example.com', '202-555-0109', CURRENT_DATE - INTERVAL 93 DAY),
        (10, 'Rowan', 'Ellis', 'demo.member10@example.com', '202-555-0110', CURRENT_DATE - INTERVAL 94 DAY),
        (11, 'Alex', 'Moreno', 'demo.member11@example.com', '202-555-0111', CURRENT_DATE - INTERVAL 95 DAY),
        (12, 'Skyler', 'Ford', 'demo.member12@example.com', '202-555-0112', CURRENT_DATE - INTERVAL 96 DAY),
        (13, 'Sage', 'Kim', 'demo.member13@example.com', '202-555-0113', CURRENT_DATE - INTERVAL 97 DAY),
        (14, 'Finley', 'Brooks', 'demo.member14@example.com', '202-555-0114', CURRENT_DATE - INTERVAL 98 DAY),
        (15, 'Remy', 'Silva', 'demo.member15@example.com', '202-555-0115', CURRENT_DATE - INTERVAL 99 DAY);
    INSERT INTO Loans (copy_id, member_id, borrow_date, due_date, is_returned) VALUES
        (1, 1, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (2, 2, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (3, 3, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (4, 4, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (5, 5, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (6, 6, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (7, 7, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (8, 8, CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 16 DAY, 1),
        (9, 9, CURRENT_DATE - INTERVAL 3 DAY, CURRENT_DATE + INTERVAL 11 DAY, 0),
        (10, 10, CURRENT_DATE - INTERVAL 3 DAY, CURRENT_DATE + INTERVAL 11 DAY, 0),
        (11, 11, CURRENT_DATE - INTERVAL 3 DAY, CURRENT_DATE + INTERVAL 11 DAY, 0),
        (12, 12, CURRENT_DATE - INTERVAL 3 DAY, CURRENT_DATE + INTERVAL 11 DAY, 0),
        (13, 13, CURRENT_DATE - INTERVAL 21 DAY, CURRENT_DATE - INTERVAL 7 DAY, 0),
        (14, 14, CURRENT_DATE - INTERVAL 21 DAY, CURRENT_DATE - INTERVAL 7 DAY, 0),
        (15, 15, CURRENT_DATE - INTERVAL 21 DAY, CURRENT_DATE - INTERVAL 7 DAY, 0);

    COMMIT;
    SELECT 'Demo data loaded.' AS result;
END//
DELIMITER ;

CALL load_library_course_demo();
DROP PROCEDURE load_library_course_demo;
