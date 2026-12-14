-- ============================================================================
-- studentlab: η βάση όπως είναι στο τέλος της ενότητας 13 του lab-db
-- (φοιτητές, μαθήματα, εγγραφές). Σημείο εκκίνησης για το lab-sessions-auth.
--
-- Τρέξτε το ως root:
--   mysql -u root -p < studentlab-start.sql
--   docker exec -i studentlab-mysql mysql -u root -proot < studentlab-start.sql
--
-- Μπορεί να τρέξει και δεύτερη φορά: δεν σβήνει και δεν διπλασιάζει δεδομένα.
-- ============================================================================

-- Τα ελληνικά του script φτάνουν σωστά στη MySQL ακόμα κι αν το τερματικό δεν είναι UTF-8
SET NAMES utf8mb4;

-- 1. Η βάση
CREATE DATABASE IF NOT EXISTS studentlab
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2. Ο χρήστης της εφαρμογής, με δικαιώματα μόνο στη βάση studentlab.
--    Docker: αλλάξτε το 'localhost' σε '%' και στις δύο γραμμές (lab-db, ενότητα 3).
CREATE USER IF NOT EXISTS 'studentlab'@'localhost' IDENTIFIED BY 'studentlab123';
GRANT ALL PRIVILEGES ON studentlab.* TO 'studentlab'@'localhost';
FLUSH PRIVILEGES;

USE studentlab;

-- 3. Φοιτητές (lab-db, ενότητα 4)
CREATE TABLE IF NOT EXISTS students (
    am      INT          PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email   VARCHAR(255) NOT NULL
);

-- 4. Μαθήματα και εγγραφές (lab-db, ενότητα 13.2)
CREATE TABLE IF NOT EXISTS courses (
    id    INT          PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    ects  INT          NOT NULL,
    CHECK (ects BETWEEN 1 AND 30)
);

CREATE TABLE IF NOT EXISTS enrollments (
    student_am INT NOT NULL,
    course_id  INT NOT NULL,
    grade      INT NULL,                -- NULL: γραμμένος, χωρίς βαθμό ακόμα

    PRIMARY KEY (student_am, course_id),
    FOREIGN KEY (student_am) REFERENCES students (am) ON DELETE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses (id),
    CHECK (grade BETWEEN 0 AND 10)
);

-- 5. Αρχικά δεδομένα. INSERT IGNORE: αν υπάρχουν ήδη, απλώς προσπερνιούνται.
INSERT IGNORE INTO students (am, name, surname, email) VALUES
    (21390001, 'Γιώργος', 'Παπαδόπουλος', 'gpap@uniwa.gr'),
    (21390002, 'Μαρία',   'Νικολάου',     'mnik@uniwa.gr');

INSERT IGNORE INTO courses (id, title, ects) VALUES
    (1, 'Προγραμματισμός Διαδικτύου', 6),
    (2, 'Βάσεις Δεδομένων', 6),
    (3, 'Αντικειμενοστρεφής Προγραμματισμός', 5),
    (4, 'Δίκτυα Υπολογιστών', 5);

INSERT IGNORE INTO enrollments (student_am, course_id, grade) VALUES
    (21390001, 1, 8),
    (21390001, 2, NULL),
    (21390002, 1, 6);

SELECT COUNT(*) AS students FROM students;
SELECT COUNT(*) AS courses FROM courses;
SELECT COUNT(*) AS enrollments FROM enrollments;
