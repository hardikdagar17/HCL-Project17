-- ============================================================================
-- ORACLE ANALYTICAL VIEWS
-- Project: GradeSight - Student Performance and Attendance Analytics
-- File: sql/oracle/05_views.sql
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. VIEW: vw_pass_rate
-- Department-level breakdown of student enrollment, passed count, failed count,
-- pass rate percentage, average score, average GPA, and average attendance.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_pass_rate AS
SELECT 
    s.department,
    COUNT(r.student_id)                                                     AS total_students,
    SUM(CASE WHEN r.result_status = 'Passed' THEN 1 ELSE 0 END)             AS passed_students,
    SUM(CASE WHEN r.result_status = 'Failed' THEN 1 ELSE 0 END)             AS failed_students,
    ROUND(AVG(CASE WHEN r.result_status = 'Passed' THEN 1.0 ELSE 0.0 END) * 100, 2) AS pass_rate_pct,
    ROUND(AVG(r.overall_percentage), 2)                                     AS avg_score,
    ROUND(AVG(r.cgpa), 2)                                                   AS avg_cgpa,
    ROUND(AVG(r.attendance_pct), 2)                                         AS avg_attendance_pct
FROM STUDENTS s
JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
GROUP BY s.department;

COMMENT ON VIEW vw_pass_rate IS 'Aggregated departmental pass/fail rates, mean GPAs, and average attendance compliance.';

-- ----------------------------------------------------------------------------
-- 2. VIEW: vw_toppers
-- Highlights the top performing student(s) per department using RANK() = 1.
-- Gracefully handles rank ties by showing all tied students at the #1 position.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_toppers AS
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
        r.rank_standard AS college_rank,
        RANK() OVER (PARTITION BY s.department ORDER BY r.overall_percentage DESC, r.cgpa DESC) AS dept_rank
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
WHERE dept_rank = 1;

COMMENT ON VIEW vw_toppers IS 'Departmental academic toppers identified via RANK() with tie support.';

-- ----------------------------------------------------------------------------
-- 3. VIEW: vw_low_attendance
-- Lists all students falling below the mandatory university 75% attendance threshold,
-- sorted in ascending order (most critical deficits first), with their risk category.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_low_attendance AS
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
    r.risk_category,
    CASE 
        WHEN a.attendance_pct < 65.0 THEN 'Detained / Critical'
        ELSE 'Condonation / Warning'
    END AS administrative_status
FROM STUDENTS s
JOIN STUDENT_ATTENDANCE a ON s.student_id = a.student_id
JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
WHERE a.attendance_pct < 75.0;

COMMENT ON VIEW vw_low_attendance IS 'Actionable list of attendance-short students (<75%) for faculty intervention.';

-- ----------------------------------------------------------------------------
-- 4. VIEW: vw_department_summary
-- Executive dashboard summary displaying enrollment, academic scores, GPA,
-- attendance, and counts across all 4 quadrants of the risk matrix.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_department_summary AS
SELECT 
    s.department,
    COUNT(s.student_id)                                                                     AS total_enrolled,
    ROUND(AVG(r.overall_percentage), 2)                                                     AS avg_score,
    ROUND(AVG(r.cgpa), 2)                                                                   AS avg_gpa,
    ROUND(AVG(r.attendance_pct), 2)                                                         AS avg_attendance,
    ROUND(AVG(CASE WHEN r.result_status = 'Passed' THEN 1.0 ELSE 0.0 END) * 100, 2)         AS pass_rate_pct,
    SUM(CASE WHEN r.risk_category = 'Critical Risk (Acad + Att)' THEN 1 ELSE 0 END)         AS critical_risk_count,
    SUM(CASE WHEN r.risk_category = 'Academic Risk' THEN 1 ELSE 0 END)                      AS academic_risk_count,
    SUM(CASE WHEN r.risk_category = 'Attendance Risk' THEN 1 ELSE 0 END)                    AS attendance_risk_count,
    SUM(CASE WHEN r.risk_category = 'Safe / Good Standing' THEN 1 ELSE 0 END)               AS safe_count
FROM STUDENTS s
JOIN STUDENT_RESULTS r ON s.student_id = r.student_id
GROUP BY s.department;

COMMENT ON VIEW vw_department_summary IS 'Comprehensive department-level KPI and risk matrix summary.';
