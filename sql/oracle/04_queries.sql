-- ============================================================================
-- ORACLE ANALYTICAL QUERIES (CTEs, WINDOW FUNCTIONS & RANKING)
-- Project: GradeSight - Student Performance and Attendance Analytics
-- File: sql/oracle/04_queries.sql
-- ============================================================================

-- ----------------------------------------------------------------------------
-- QUERY 1: DEPARTMENT TOPPERS (WITH TIE RESOLUTION)
-- Uses RANK() partitioned by department. If two students tie for 1st place,
-- both are returned as department toppers without arbitrary tie-breaking.
-- ----------------------------------------------------------------------------
WITH DeptRanked AS (
    SELECT 
        s.student_id,
        s.student_name,
        s.department,
        s.section,
        r.overall_percentage,
        r.cgpa,
        r.final_grade,
        r.attendance_pct,
        r.rank_standard as college_rank,
        RANK() OVER (PARTITION BY s.department ORDER BY r.overall_percentage DESC, r.cgpa DESC) as dept_rank
    FROM STUDENTS s
    JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
)
SELECT 
    department,
    student_id,
    student_name,
    section,
    overall_percentage,
    cgpa,
    final_grade,
    attendance_pct,
    college_rank
FROM DeptRanked
WHERE dept_rank = 1
ORDER BY department, college_rank;

-- ----------------------------------------------------------------------------
-- QUERY 2: STANDARD COMPETITION RANKING VS DENSE RANKING
-- Contrasts RANK() (1224) where ties skip trailing ranks vs DENSE_RANK() (1223).
-- Highlights identical score handling and shows skipped ranks.
-- ----------------------------------------------------------------------------
SELECT 
    s.student_id,
    s.student_name,
    s.department,
    r.overall_percentage,
    r.cgpa,
    r.final_grade,
    RANK() OVER (ORDER BY r.overall_percentage DESC) as standard_comp_rank,
    DENSE_RANK() OVER (ORDER BY r.overall_percentage DESC) as dense_rank,
    ROW_NUMBER() OVER (ORDER BY r.overall_percentage DESC, s.student_id ASC) as unique_row_num
FROM STUDENTS s
JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
WHERE r.overall_percentage >= 75.0
ORDER BY r.overall_percentage DESC, s.student_id
FETCH FIRST 25 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- QUERY 3: RISK MATRIX DISTRIBUTION & COHORT SHARES
-- Aggregates student counts and percentage shares across the 4 risk quadrants.
-- ----------------------------------------------------------------------------
WITH RiskMetrics AS (
    SELECT 
        risk_category,
        COUNT(*) as student_count,
        ROUND(AVG(overall_percentage), 2) as avg_score,
        ROUND(AVG(cgpa), 2) as avg_gpa,
        ROUND(AVG(attendance_pct), 2) as avg_attendance,
        SUM(CASE WHEN result_status = 'Passed' THEN 1 ELSE 0 END) as passed_count,
        SUM(CASE WHEN result_status = 'Failed' THEN 1 ELSE 0 END) as failed_count
    FROM STUDENT_RESULTS
    GROUP BY risk_category
)
SELECT 
    risk_category,
    student_count,
    ROUND((student_count / (SELECT COUNT(*) FROM STUDENT_RESULTS)) * 100, 2) as pct_of_cohort,
    avg_score,
    avg_gpa,
    avg_attendance,
    passed_count,
    failed_count
FROM RiskMetrics
ORDER BY student_count DESC;

-- ----------------------------------------------------------------------------
-- QUERY 4: DETAILED LOW ATTENDANCE AUDIT (< 75% THRESHOLD)
-- Lists students ineligible for end-semester exams, sorted by lowest attendance first.
-- ----------------------------------------------------------------------------
SELECT 
    s.student_id,
    s.student_name,
    s.department,
    s.section,
    a.attended_classes,
    a.total_classes,
    a.attendance_pct,
    r.overall_percentage,
    r.cgpa,
    r.result_status,
    r.risk_category,
    CASE 
        WHEN a.attendance_pct < 65.0 THEN 'Detained (Severe Deficit)'
        ELSE 'Condonation Eligible (Marginal Deficit)'
    END as institutional_action
FROM STUDENTS s
JOIN STUDENT_ATTENDANCE a ON s.student_id = a.student_id
JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
WHERE a.attendance_pct < 75.0
ORDER BY a.attendance_pct ASC, r.overall_percentage ASC;

-- ----------------------------------------------------------------------------
-- QUERY 5: SUBJECT-WISE PERFORMANCE & HARDEST SUBJECT RANKING
-- Evaluates pass rates, average marks, and failure counts per subject.
-- ----------------------------------------------------------------------------
WITH SubjectStats AS (
    SELECT 
        m.subject_code,
        m.subject_name,
        m.credits,
        COUNT(m.student_id) as total_candidates,
        ROUND(AVG(m.total_marks), 2) as avg_marks,
        ROUND(MIN(m.total_marks), 2) as min_marks,
        ROUND(MAX(m.total_marks), 2) as max_marks,
        SUM(CASE WHEN m.total_marks < 40.0 OR m.is_absent = 1 THEN 1 ELSE 0 END) as failed_candidates,
        SUM(CASE WHEN m.is_absent = 1 THEN 1 ELSE 0 END) as absent_candidates
    FROM STUDENT_MARKS m
    GROUP BY m.subject_code, m.subject_name, m.credits
)
SELECT 
    subject_code,
    subject_name,
    credits,
    total_candidates,
    avg_marks,
    failed_candidates,
    absent_candidates,
    ROUND((failed_candidates / total_candidates) * 100, 2) as failure_rate_pct,
    DENSE_RANK() OVER (ORDER BY (failed_candidates / total_candidates) DESC) as difficulty_rank
FROM SubjectStats
ORDER BY failure_rate_pct DESC;

-- ----------------------------------------------------------------------------
-- QUERY 6: ACADEMIC PERFORMANCE ACROSS ATTENDANCE QUARTILES (NTILE)
-- Divides students into 4 attendance quartiles and compares GPA and pass rate.
-- ----------------------------------------------------------------------------
WITH AttendanceQuartiles AS (
    SELECT 
        s.student_id,
        r.overall_percentage,
        r.cgpa,
        r.result_status,
        r.attendance_pct,
        NTILE(4) OVER (ORDER BY r.attendance_pct ASC) as att_quartile
    FROM STUDENTS s
    JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
)
SELECT 
    att_quartile,
    CASE att_quartile
        WHEN 1 THEN 'Q1: Lowest Attendance (Bottom 25%)'
        WHEN 2 THEN 'Q2: Low-Mid Attendance'
        WHEN 3 THEN 'Q3: Mid-High Attendance'
        WHEN 4 THEN 'Q4: Highest Attendance (Top 25%)'
    END as quartile_description,
    COUNT(*) as student_count,
    ROUND(MIN(attendance_pct), 2) as min_att,
    ROUND(MAX(attendance_pct), 2) as max_att,
    ROUND(AVG(attendance_pct), 2) as avg_attendance,
    ROUND(AVG(overall_percentage), 2) as avg_score,
    ROUND(AVG(cgpa), 2) as avg_gpa,
    ROUND(AVG(CASE WHEN result_status = 'Passed' THEN 1.0 ELSE 0.0 END) * 100, 2) as pass_rate_pct
FROM AttendanceQuartiles
GROUP BY att_quartile
ORDER BY att_quartile ASC;

-- ----------------------------------------------------------------------------
-- QUERY 7: CUMULATIVE SCORE DISTRIBUTION & PERCENTILE RANKING
-- Computes PERCENT_RANK() and CUME_DIST() for percentile analysis.
-- ----------------------------------------------------------------------------
SELECT 
    student_id,
    overall_percentage,
    cgpa,
    final_grade,
    ROUND(PERCENT_RANK() OVER (ORDER BY overall_percentage ASC) * 100, 2) as percentile_rank,
    ROUND(CUME_DIST() OVER (ORDER BY overall_percentage ASC) * 100, 2) as cumulative_distribution
FROM STUDENT_RESULTS
ORDER BY overall_percentage DESC
FETCH FIRST 20 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- QUERY 8: DEPARTMENTAL GRADE DISTRIBUTION MATRIX
-- Aggregates letter grade counts per department.
-- ----------------------------------------------------------------------------
SELECT 
    s.department,
    COUNT(r.student_id) as total_students,
    SUM(CASE WHEN r.final_grade = 'A+' THEN 1 ELSE 0 END) as grade_a_plus,
    SUM(CASE WHEN r.final_grade = 'A'  THEN 1 ELSE 0 END) as grade_a,
    SUM(CASE WHEN r.final_grade = 'B+' THEN 1 ELSE 0 END) as grade_b_plus,
    SUM(CASE WHEN r.final_grade = 'B'  THEN 1 ELSE 0 END) as grade_b,
    SUM(CASE WHEN r.final_grade = 'C'  THEN 1 ELSE 0 END) as grade_c,
    SUM(CASE WHEN r.final_grade = 'D'  THEN 1 ELSE 0 END) as grade_d,
    SUM(CASE WHEN r.final_grade = 'F'  THEN 1 ELSE 0 END) as grade_f
FROM STUDENTS s
JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
GROUP BY s.department
ORDER BY s.department;

-- ----------------------------------------------------------------------------
-- QUERY 9: ARREAR DEPTH ANALYSIS (SINGLE VS MULTI-SUBJECT FAILS)
-- ----------------------------------------------------------------------------
WITH StudentFails AS (
    SELECT 
        student_id,
        SUM(CASE WHEN total_marks < 40.0 OR is_absent = 1 THEN 1 ELSE 0 END) as failed_subjects_count
    FROM STUDENT_MARKS
    GROUP BY student_id
)
SELECT 
    failed_subjects_count as arrears_count,
    COUNT(*) as student_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM STUDENTS), 2) as pct_of_total_students
FROM StudentFails
GROUP BY failed_subjects_count
ORDER BY failed_subjects_count ASC;

-- ----------------------------------------------------------------------------
-- QUERY 10: TOP 3 STUDENTS PER DEPARTMENT (PODIUM VIEW WITH TIES)
-- ----------------------------------------------------------------------------
WITH PodiumRanked AS (
    SELECT 
        s.student_id,
        s.student_name,
        s.department,
        r.overall_percentage,
        r.cgpa,
        r.final_grade,
        RANK() OVER (PARTITION BY s.department ORDER BY r.overall_percentage DESC, r.cgpa DESC) as dept_rank
    FROM STUDENTS s
    JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
)
SELECT 
    department,
    dept_rank as podium_position,
    student_id,
    student_name,
    overall_percentage,
    cgpa,
    final_grade
FROM PodiumRanked
WHERE dept_rank <= 3
ORDER BY department, dept_rank;
