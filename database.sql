-- Drop tables in reverse order of dependency to avoid foreign key constraints
DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS timetable;
DROP TABLE IF EXISTS notices;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS faculty;

-- Create the faculty table first as it's a dependency for other tables
CREATE TABLE faculty (
    faculty_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    department TEXT,
    designation TEXT
);

CREATE TABLE students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    roll_no TEXT UNIQUE,
    enrollment_no TEXT UNIQUE,
    department TEXT,
    year INTEGER,
    semester INTEGER
);

CREATE TABLE subjects (
    subject_code TEXT PRIMARY KEY,
    subject_name TEXT NOT NULL,
    faculty_id INTEGER,
    FOREIGN KEY (faculty_id) REFERENCES faculty(faculty_id)
);

CREATE TABLE notices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT CHECK(category IN ('Exam', 'Holiday', 'Event', 'General')),
    date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    posted_by INTEGER,
    FOREIGN KEY (posted_by) REFERENCES faculty(faculty_id)
);

CREATE TABLE attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject_code TEXT,
    date DATE NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (subject_code) REFERENCES subjects(subject_code)
);

CREATE TABLE marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject_code TEXT,
    exam_type TEXT,
    marks_obtained INTEGER,
    total_marks INTEGER,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (subject_code) REFERENCES subjects(subject_code)
);

CREATE TABLE timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT NOT NULL,
    subject_code TEXT,
    time TEXT,
    room_no TEXT,
    FOREIGN KEY (subject_code) REFERENCES subjects(subject_code)
);

