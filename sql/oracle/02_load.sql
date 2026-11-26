-- ============================================================================
-- ORACLE DATA LOADING SCRIPTS & SQL*LOADER CONFIGURATION
-- Project: GradeSight - Student Performance and Attendance Analytics
-- File: sql/oracle/02_load.sql
-- ============================================================================

/*
--------------------------------------------------------------------------------
PART A: SQL*LOADER CONTROL FILE DEFINITIONS (For High-Volume CLI Loading)
--------------------------------------------------------------------------------

1. students.ctl:
----------------------------------------
LOAD DATA
INFILE 'students_clean.csv'
INTO TABLE STUDENTS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    student_id      CHAR(20),
    student_name    CHAR(100),
    gender          CHAR(10),
    department      CHAR(60),
    section         CHAR(10),
    semester        CHAR(20)
)

Command to run:
sqlldr userid=username/password@db control=students.ctl log=students.log bad=students.bad

2. attendance.ctl:
----------------------------------------
LOAD DATA
INFILE 'attendance_clean.csv'
INTO TABLE STUDENT_ATTENDANCE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    student_id          CHAR(20),
    total_classes       INTEGER EXTERNAL,
    attended_classes    INTEGER EXTERNAL,
    attendance_pct      DECIMAL EXTERNAL,
    is_eligible         EXPRESSION "CASE WHEN :attendance_pct >= 75.0 THEN 'Y' ELSE 'N' END"
)

3. marks.ctl:
----------------------------------------
LOAD DATA
INFILE 'marks_clean.csv'
INTO TABLE STUDENT_MARKS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    student_id      CHAR(20),
    subject_code    CHAR(20),
    subject_name    CHAR(100),
    credits         INTEGER EXTERNAL,
    internal_marks  DECIMAL EXTERNAL,
    midterm_marks   DECIMAL EXTERNAL,
    endsem_marks    DECIMAL EXTERNAL,
    total_marks     DECIMAL EXTERNAL,
    is_absent       INTEGER EXTERNAL
)
--------------------------------------------------------------------------------
*/

-- ----------------------------------------------------------------------------
-- PART B: SAMPLE DIRECT BULK INSERT SCRIPT (FOR IMMEDIATE SQL EXECUTION)
-- Loads benchmark test cohort directly into Oracle tables
-- ----------------------------------------------------------------------------

-- 1. Insert Master Students (Benchmark Sample)
INSERT ALL
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024001', 'Vivaan Yadav', 'Male', 'Electronics & Communication', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024002', 'Jyoti Malhotra', 'Female', 'Civil Engineering', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024003', 'Aditya Sharma', 'Male', 'Computer Science', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024004', 'Sakshi Sharma', 'Female', 'Civil Engineering', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024005', 'Suraj Kulkarni', 'Male', 'Mechanical Engineering', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024006', 'Neha Rathore', 'Female', 'Computer Science', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024007', 'Deepak Singh', 'Male', 'Information Technology', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024008', 'Deepak Malhotra', 'Male', 'Computer Science', 'B', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024009', 'Kavita Pandey', 'Female', 'Electronics & Communication', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024010', 'Yash Malhotra', 'Male', 'Mechanical Engineering', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024011', 'Rishabh Pandey', 'Male', 'Electronics & Communication', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024012', 'Aditya Agarwal', 'Male', 'Information Technology', 'B', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024013', 'Rudra Shukla', 'Male', 'Computer Science', 'B', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024014', 'Saloni Dubey', 'Female', 'Electronics & Communication', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024015', 'Meera Agarwal', 'Female', 'Electronics & Communication', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024016', 'Shaurya Kulkarni', 'Male', 'Information Technology', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024017', 'Neha Dagar', 'Female', 'Civil Engineering', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024018', 'Rajesh Trivedi', 'Male', 'Computer Science', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024019', 'Gaurav Reddy', 'Male', 'Electronics & Communication', 'A', 'Semester 3')
    INTO STUDENTS (student_id, student_name, gender, department, section, semester) VALUES ('STU2024020', 'Muskan Goyal', 'Female', 'Electronics & Communication', 'A', 'Semester 3')
SELECT * FROM dual;

-- 2. Insert Student Attendance Tracking
INSERT ALL
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024001', 100, 95, 95.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024002', 100, 88, 88.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024003', 100, 82, 82.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024004', 100, 78, 78.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024005', 100, 76, 76.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024006', 100, 80, 80.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024007', 100, 85, 85.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024008', 100, 88, 88.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024009', 100, 84, 84.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024010', 100, 62, 62.0, 'N')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024011', 100, 80, 80.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024012', 100, 55, 55.0, 'N')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024013', 100, 94, 94.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024014', 100, 86, 86.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024015', 100, 82, 82.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024016', 100, 98, 98.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024017', 100, 90, 90.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024018', 100, 75, 75.0, 'Y')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024019', 100, 74, 74.0, 'N')
    INTO STUDENT_ATTENDANCE (student_id, total_classes, attended_classes, attendance_pct, is_eligible) VALUES ('STU2024020', 100, 80, 80.0, 'Y')
SELECT * FROM dual;

COMMIT;
