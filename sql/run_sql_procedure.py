"""
SQLite Verification Engine for PL/SQL Procedure & Grading Logic
Translates the Oracle PL/SQL stored procedure & package logic into SQLite,
runs the cleaned 500-student dataset, executes batch grading, updates ranks via window functions,
and exposes verification views for the 20-student hand-check.
"""

import os
import sqlite3
import pandas as pd

DB_PATH = "data/processed/academic_records.db"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Schema DDL matching Oracle PL/SQL definitions
    cursor.execute("""
    CREATE TABLE STUDENTS (
        student_id      TEXT PRIMARY KEY,
        student_name    TEXT NOT NULL,
        gender          TEXT,
        department      TEXT,
        section         TEXT,
        semester        TEXT
    );
    """)
    
    cursor.execute("""
    CREATE TABLE STUDENT_ATTENDANCE (
        attendance_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id      TEXT REFERENCES STUDENTS(student_id),
        total_classes   INTEGER NOT NULL,
        attended_classes INTEGER NOT NULL,
        attendance_pct  REAL,
        is_eligible     TEXT CHECK (is_eligible IN ('Y', 'N'))
    );
    """)
    
    cursor.execute("""
    CREATE TABLE STUDENT_MARKS (
        mark_id         INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id      TEXT REFERENCES STUDENTS(student_id),
        subject_code    TEXT NOT NULL,
        subject_name    TEXT NOT NULL,
        credits         INTEGER DEFAULT 3,
        internal_marks  REAL DEFAULT 0,
        midterm_marks   REAL DEFAULT 0,
        endsem_marks    REAL DEFAULT 0,
        total_marks     REAL,
        subject_grade   TEXT,
        grade_point     REAL,
        is_absent       INTEGER DEFAULT 0
    );
    """)
    
    cursor.execute("""
    CREATE TABLE STUDENT_RESULTS (
        result_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id      TEXT UNIQUE REFERENCES STUDENTS(student_id),
        total_marks_obtained REAL,
        max_marks       REAL,
        overall_percentage REAL,
        cgpa            REAL,
        final_grade     TEXT,
        grade_remark    TEXT,
        result_status   TEXT CHECK (result_status IN ('Passed', 'Failed')),
        attendance_pct  REAL,
        risk_category   TEXT,
        rank            INTEGER,
        dense_rank      INTEGER,
        evaluated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # Create indexes for analytical performance
    cursor.execute("CREATE INDEX idx_marks_student ON STUDENT_MARKS(student_id);")
    cursor.execute("CREATE INDEX idx_attendance_student ON STUDENT_ATTENDANCE(student_id);")
    cursor.execute("CREATE INDEX idx_results_perf ON STUDENT_RESULTS(overall_percentage DESC, cgpa DESC);")
    
    conn.commit()
    return conn

def calc_grade_and_points(score):
    """Corresponds to PL/SQL calc_grade_and_points procedure"""
    if score is None or score < 0 or score > 100:
        return 'N/A', 0.0, 'Invalid Score'
    elif score >= 90.0:
        return 'A+', 10.0, 'Outstanding'
    elif score >= 80.0:
        return 'A', 9.0, 'Excellent'
    elif score >= 70.0:
        return 'B+', 8.0, 'Very Good'
    elif score >= 60.0:
        return 'B', 7.0, 'Good'
    elif score >= 50.0:
        return 'C', 6.0, 'Average'
    elif score >= 40.0:
        return 'D', 5.0, 'Pass'
    else:
        return 'F', 0.0, 'Fail'

def calc_student_grade_proc(conn, student_id):
    """Corresponds to PL/SQL calc_student_grade_proc(p_student_id)"""
    cursor = conn.cursor()
    
    # Verify student
    cursor.execute("SELECT COUNT(*) FROM STUDENTS WHERE student_id = ?", (student_id,))
    if cursor.fetchone()[0] == 0:
        raise ValueError(f"Student {student_id} not found")
        
    # Process marks
    cursor.execute("""
        SELECT mark_id, internal_marks, midterm_marks, endsem_marks, credits, is_absent 
        FROM STUDENT_MARKS 
        WHERE student_id = ?
    """, (student_id,))
    marks_records = cursor.fetchall()
    
    total_obtained = 0.0
    max_marks = 0.0
    weighted_points = 0.0
    total_credits = 0
    failed_subjects = 0
    
    for mark_id, internal, midterm, endsem, credits, is_absent in marks_records:
        if is_absent:
            sub_total = 0.0
            grade = 'F'
            gp = 0.0
            remark = 'Fail'
            failed_subjects += 1
        else:
            sub_total = (internal or 0) + (midterm or 0) + (endsem or 0)
            grade, gp, remark = calc_grade_and_points(sub_total)
            if sub_total < 40.0:
                failed_subjects += 1
                
        cursor.execute("""
            UPDATE STUDENT_MARKS 
            SET total_marks = ?, subject_grade = ?, grade_point = ?
            WHERE mark_id = ?
        """, (sub_total, grade, gp, mark_id))
        
        total_obtained += sub_total
        max_marks += 100.0
        credits_val = credits or 3
        weighted_points += (gp * credits_val)
        total_credits += credits_val
            
    overall_pct = round((total_obtained / max_marks) * 100.0, 2) if max_marks > 0 else 0.0
    cgpa = round(weighted_points / total_credits, 2) if total_credits > 0 else 0.0
    final_grade, _, grade_remark = calc_grade_and_points(overall_pct)
    result_status = 'Passed' if (failed_subjects == 0 and cgpa >= 5.0) else 'Failed'
    
    # Attendance lookup
    cursor.execute("SELECT attendance_pct FROM STUDENT_ATTENDANCE WHERE student_id = ?", (student_id,))
    att_row = cursor.fetchone()
    att_pct = att_row[0] if att_row else 0.0
    
    # Risk categorization
    is_low_att = att_pct < 75.0
    is_low_acad = (overall_pct < 50.0) or (failed_subjects > 0) or (cgpa < 5.0)
    
    if is_low_att and is_low_acad:
        risk_cat = 'Critical Risk (Acad + Att)'
    elif is_low_acad:
        risk_cat = 'Academic Risk'
    elif is_low_att:
        risk_cat = 'Attendance Risk'
    else:
        risk_cat = 'Safe / Good Standing'
        
    cursor.execute("""
        INSERT INTO STUDENT_RESULTS (
            student_id, total_marks_obtained, max_marks, overall_percentage,
            cgpa, final_grade, grade_remark, result_status, attendance_pct, risk_category
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(student_id) DO UPDATE SET
            total_marks_obtained = excluded.total_marks_obtained,
            max_marks = excluded.max_marks,
            overall_percentage = excluded.overall_percentage,
            cgpa = excluded.cgpa,
            final_grade = excluded.final_grade,
            grade_remark = excluded.grade_remark,
            result_status = excluded.result_status,
            attendance_pct = excluded.attendance_pct,
            risk_category = excluded.risk_category
    """, (student_id, total_obtained, max_marks, overall_pct, cgpa, final_grade, grade_remark, result_status, att_pct, risk_cat))
    conn.commit()

def batch_process_student_grades(conn):
    """Corresponds to PL/SQL batch_process_student_grades procedure"""
    cursor = conn.cursor()
    cursor.execute("SELECT student_id, student_name FROM STUDENTS ORDER BY student_id")
    students = cursor.fetchall()
    
    processed = 0
    passed = 0
    failed = 0
    
    for s_id, s_name in students:
        calc_student_grade_proc(conn, s_id)
        processed += 1
        
        cursor.execute("SELECT result_status FROM STUDENT_RESULTS WHERE student_id = ?", (s_id,))
        res = cursor.fetchone()[0]
        if res == 'Passed':
            passed += 1
        else:
            failed += 1
            
    # Update Standard Competition Rank (RANK) and Dense Rank (DENSE_RANK)
    cursor.execute("""
    WITH Ranked AS (
        SELECT 
            student_id,
            RANK() OVER (ORDER BY overall_percentage DESC) as rk,
            DENSE_RANK() OVER (ORDER BY overall_percentage DESC) as drk
        FROM STUDENT_RESULTS
    )
    UPDATE STUDENT_RESULTS
    SET 
        rank = (SELECT rk FROM Ranked WHERE Ranked.student_id = STUDENT_RESULTS.student_id),
        dense_rank = (SELECT drk FROM Ranked WHERE Ranked.student_id = STUDENT_RESULTS.student_id);
    """)
    conn.commit()
    
    print("\n================ PL/SQL SIMULATION RUN: BATCH EVALUATION ================")
    print(f"Total Students Processed : {processed}")
    print(f"Passed Students          : {passed}")
    print(f"Failed Students          : {failed}")
    print(f"Pass Percentage          : {(passed / processed) * 100:.2f}%")
    print("=========================================================================\n")

def create_views(conn):
    """Create analytical SQL views matching PL/SQL specifications"""
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS vw_pass_rate AS
    SELECT 
        s.department,
        COUNT(r.student_id) as total_students,
        SUM(CASE WHEN r.result_status = 'Passed' THEN 1 ELSE 0 END) as passed_students,
        SUM(CASE WHEN r.result_status = 'Failed' THEN 1 ELSE 0 END) as failed_students,
        ROUND(AVG(CASE WHEN r.result_status = 'Passed' THEN 1.0 ELSE 0.0 END) * 100, 2) as pass_rate_pct,
        ROUND(AVG(r.overall_percentage), 2) as avg_score,
        ROUND(AVG(r.cgpa), 2) as avg_cgpa,
        ROUND(AVG(r.attendance_pct), 2) as avg_attendance
    FROM STUDENTS s
    JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
    GROUP BY s.department;
    """)
    
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS vw_toppers AS
    WITH DeptRanked AS (
        SELECT 
            s.student_id,
            s.student_name,
            s.department,
            s.section,
            r.overall_percentage,
            r.cgpa,
            r.final_grade,
            r.rank as overall_rank,
            RANK() OVER (PARTITION BY s.department ORDER BY r.overall_percentage DESC) as dept_rank
        FROM STUDENTS s
        JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
    )
    SELECT * FROM DeptRanked WHERE dept_rank = 1;
    """)
    
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS vw_low_attendance AS
    SELECT 
        s.student_id,
        s.student_name,
        s.department,
        s.section,
        a.total_classes,
        a.attended_classes,
        a.attendance_pct,
        r.overall_percentage,
        r.cgpa,
        r.result_status,
        r.risk_category
    FROM STUDENTS s
    JOIN STUDENT_ATTENDANCE a ON s.student_id = a.student_id
    JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
    WHERE a.attendance_pct < 75.0
    ORDER BY a.attendance_pct ASC;
    """)
    
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS vw_department_summary AS
    SELECT 
        s.department,
        COUNT(s.student_id) as total_enrolled,
        ROUND(AVG(r.overall_percentage), 2) as avg_score,
        ROUND(AVG(r.cgpa), 2) as avg_gpa,
        ROUND(AVG(r.attendance_pct), 2) as avg_attendance,
        ROUND(AVG(CASE WHEN r.result_status = 'Passed' THEN 1.0 ELSE 0.0 END) * 100, 2) as pass_rate_pct,
        SUM(CASE WHEN r.risk_category = 'Critical Risk (Acad + Att)' THEN 1 ELSE 0 END) as critical_risk_count,
        SUM(CASE WHEN r.risk_category = 'Academic Risk' THEN 1 ELSE 0 END) as academic_risk_count,
        SUM(CASE WHEN r.risk_category = 'Attendance Risk' THEN 1 ELSE 0 END) as attendance_risk_count,
        SUM(CASE WHEN r.risk_category = 'Safe / Good Standing' THEN 1 ELSE 0 END) as safe_count
    FROM STUDENTS s
    JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
    GROUP BY s.department;
    """)
    conn.commit()

def run():
    conn = init_db()
    
    # Load from cleaned detailed marks and summary
    summary_path = "data/processed/student_performance_summary.csv"
    detailed_path = "data/processed/student_detailed_scores.csv"
    
    if not (os.path.exists(summary_path) and os.path.exists(detailed_path)):
        # Run pipeline first if not yet processed
        from python.data_pipeline import run_pipeline
        run_pipeline()
        
    df_summary = pd.read_csv(summary_path)
    df_detailed = pd.read_csv(detailed_path)
    
    # Populate STUDENTS
    df_stud_unique = df_summary[['StudentID', 'StudentName', 'Gender', 'Department', 'Section', 'Semester']].drop_duplicates()
    df_stud_unique.rename(columns={
        'StudentID': 'student_id',
        'StudentName': 'student_name',
        'Gender': 'gender',
        'Department': 'department',
        'Section': 'section',
        'Semester': 'semester'
    }).to_sql('STUDENTS', conn, if_exists='append', index=False)
    
    # Populate STUDENT_ATTENDANCE
    df_att_unique = df_summary[['StudentID', 'TotalClasses', 'ClassesAttended', 'AttendancePercentage']].drop_duplicates()
    df_att_unique.rename(columns={
        'StudentID': 'student_id',
        'TotalClasses': 'total_classes',
        'ClassesAttended': 'attended_classes',
        'AttendancePercentage': 'attendance_pct'
    }).assign(is_eligible=lambda x: x['attendance_pct'].apply(lambda p: 'Y' if p >= 75.0 else 'N')).to_sql('STUDENT_ATTENDANCE', conn, if_exists='append', index=False)
    
    # Populate STUDENT_MARKS
    df_marks_load = df_detailed[[
        'StudentID', 'SubjectCode', 'SubjectName', 'Credits',
        'InternalMarks', 'MidtermMarks', 'EndSemMarks', 'TotalMarks', 'IsAbsent'
    ]].copy()
    df_marks_load.rename(columns={
        'StudentID': 'student_id',
        'SubjectCode': 'subject_code',
        'SubjectName': 'subject_name',
        'Credits': 'credits',
        'InternalMarks': 'internal_marks',
        'MidtermMarks': 'midterm_marks',
        'EndSemMarks': 'endsem_marks',
        'TotalMarks': 'total_marks',
        'IsAbsent': 'is_absent'
    }).assign(is_absent=lambda x: x['is_absent'].astype(int)).to_sql('STUDENT_MARKS', conn, if_exists='append', index=False)
    
    print(" Populated SQLite tables matching Oracle schema with 500 clean student records.")
    
    # Execute batch evaluation
    batch_process_student_grades(conn)
    
    # Create views
    create_views(conn)
    print(" Created analytical SQL views (vw_pass_rate, vw_toppers, vw_low_attendance, vw_department_summary).")
    
    # Display preview
    results_df = pd.read_sql("SELECT student_id, overall_percentage, cgpa, final_grade, result_status, attendance_pct, risk_category, rank, dense_rank FROM STUDENT_RESULTS LIMIT 10", conn)
    print("\nSample Evaluated Results from SQLite Database:")
    print(results_df.to_string(index=False))
    
    conn.close()

if __name__ == "__main__":
    run()
