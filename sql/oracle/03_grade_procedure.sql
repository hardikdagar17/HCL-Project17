-- ============================================================================
-- ORACLE PL/SQL GRADING PROCEDURES & EVALUATION PACKAGE
-- Project: GradeSight - Student Performance and Attendance Analytics
-- File: sql/oracle/03_grade_procedure.sql
-- ============================================================================

SET SERVEROUTPUT ON SIZE UNLIMITED;

-- ----------------------------------------------------------------------------
-- 1. STANDALONE PROCEDURE: calc_grade_and_points
-- Translates a numerical mark (0-100) into letter grade, 10-point GPA point,
-- and qualitative classification remark.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE calc_grade_and_points (
    p_score        IN  NUMBER,
    p_grade        OUT VARCHAR2,
    p_grade_point  OUT NUMBER,
    p_remark       OUT VARCHAR2
)
IS
BEGIN
    IF p_score IS NULL OR p_score < 0 OR p_score > 100 THEN
        p_grade       := 'N/A';
        p_grade_point := 0.0;
        p_remark      := 'Invalid Score';
    ELSIF p_score >= 90.0 THEN
        p_grade       := 'A+';
        p_grade_point := 10.0;
        p_remark      := 'Outstanding';
    ELSIF p_score >= 80.0 THEN
        p_grade       := 'A';
        p_grade_point := 9.0;
        p_remark      := 'Excellent';
    ELSIF p_score >= 70.0 THEN
        p_grade       := 'B+';
        p_grade_point := 8.0;
        p_remark      := 'Very Good';
    ELSIF p_score >= 60.0 THEN
        p_grade       := 'B';
        p_grade_point := 7.0;
        p_remark      := 'Good';
    ELSIF p_score >= 50.0 THEN
        p_grade       := 'C';
        p_grade_point := 6.0;
        p_remark      := 'Average';
    ELSIF p_score >= 40.0 THEN
        p_grade       := 'D';
        p_grade_point := 5.0;
        p_remark      := 'Pass';
    ELSE
        p_grade       := 'F';
        p_grade_point := 0.0;
        p_remark      := 'Fail';
    END IF;
END calc_grade_and_points;
/

-- ----------------------------------------------------------------------------
-- 2. ROW-LEVEL EVALUATION PROCEDURE: calc_student_grade_proc
-- Processes all subjects for a single student, calculates GPA, checks attendance,
-- determines Pass/Fail status, assigns risk category, and upserts into STUDENT_RESULTS.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE calc_student_grade_proc (
    p_student_id IN VARCHAR2
)
IS
    v_total_obtained     NUMBER(7,2) := 0;
    v_max_marks          NUMBER(7,2) := 0;
    v_overall_pct        NUMBER(5,2) := 0;
    v_weighted_points    NUMBER(7,2) := 0;
    v_total_credits      NUMBER(4)   := 0;
    v_cgpa               NUMBER(4,2) := 0;
    v_final_grade        VARCHAR2(5);
    v_grade_remark       VARCHAR2(30);
    v_failed_subjects    NUMBER(3)   := 0;
    v_result_status      VARCHAR2(10);
    v_att_pct            NUMBER(5,2) := 0;
    v_risk_category      VARCHAR2(40);
    v_student_exists     NUMBER      := 0;

    -- Cursor to iterate through subjects
    CURSOR c_marks IS
        SELECT mark_id, internal_marks, midterm_marks, endsem_marks, credits, is_absent
        FROM STUDENT_MARKS
        WHERE student_id = p_student_id;

    v_sub_total NUMBER(5,2);
    v_sub_grade VARCHAR2(5);
    v_sub_gp    NUMBER(3,1);
    v_sub_rem   VARCHAR2(30);

BEGIN
    -- Verify student existence
    SELECT COUNT(*) INTO v_student_exists FROM STUDENTS WHERE student_id = p_student_id;
    IF v_student_exists = 0 THEN
        RAISE_APPLICATION_ERROR(-20001, 'Student ID ' || p_student_id || ' does not exist.');
    END IF;

    -- Evaluate each subject mark
    FOR r IN c_marks LOOP
        IF r.is_absent = 1 THEN
            v_sub_total := 0.0;
            v_sub_grade := 'F';
            v_sub_gp    := 0.0;
            v_failed_subjects := v_failed_subjects + 1;
        ELSE
            v_sub_total := NVL(r.internal_marks, 0) + NVL(r.midterm_marks, 0) + NVL(r.endsem_marks, 0);
            calc_grade_and_points(v_sub_total, v_sub_grade, v_sub_gp, v_sub_rem);
            IF v_sub_total < 40.0 THEN
                v_failed_subjects := v_failed_subjects + 1;
            END IF;
        END IF;

        -- Update subject-level grade and points in STUDENT_MARKS
        UPDATE STUDENT_MARKS
        SET total_marks   = v_sub_total,
            subject_grade = v_sub_grade,
            grade_point   = v_sub_gp,
            evaluated_at  = SYSTIMESTAMP
        WHERE mark_id = r.mark_id;

        -- Accumulate overall totals
        v_total_obtained  := v_total_obtained + v_sub_total;
        v_max_marks       := v_max_marks + 100.0;
        v_weighted_points := v_weighted_points + (v_sub_gp * r.credits);
        v_total_credits   := v_total_credits + r.credits;
    END LOOP;

    -- Calculate overall summary KPIs
    IF v_max_marks > 0 THEN
        v_overall_pct := ROUND((v_total_obtained / v_max_marks) * 100, 2);
    ELSE
        v_overall_pct := 0.0;
    END IF;

    IF v_total_credits > 0 THEN
        v_cgpa := ROUND(v_weighted_points / v_total_credits, 2);
    ELSE
        v_cgpa := 0.0;
    END IF;

    calc_grade_and_points(v_overall_pct, v_final_grade, v_sub_gp, v_grade_remark);

    -- Result Status: Passed only if zero subject failures and CGPA >= 5.0
    IF v_failed_subjects = 0 AND v_cgpa >= 5.0 THEN
        v_result_status := 'Passed';
    ELSE
        v_result_status := 'Failed';
    END IF;

    -- Retrieve attendance
    BEGIN
        SELECT attendance_pct INTO v_att_pct
        FROM STUDENT_ATTENDANCE
        WHERE student_id = p_student_id;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            v_att_pct := 0.0;
    END;

    -- Four-Tier Risk Categorization Matrix
    IF v_att_pct < 75.0 AND (v_overall_pct < 50.0 OR v_failed_subjects > 0 OR v_cgpa < 5.0) THEN
        v_risk_category := 'Critical Risk (Acad + Att)';
    ELSIF (v_overall_pct < 50.0 OR v_failed_subjects > 0 OR v_cgpa < 5.0) THEN
        v_risk_category := 'Academic Risk';
    ELSIF v_att_pct < 75.0 THEN
        v_risk_category := 'Attendance Risk';
    ELSE
        v_risk_category := 'Safe / Good Standing';
    END IF;

    -- Upsert results into STUDENT_RESULTS table
    MERGE INTO STUDENT_RESULTS tgt
    USING (
        SELECT 
            p_student_id as s_id,
            v_total_obtained as tot_obt,
            v_max_marks as max_m,
            v_overall_pct as pct,
            v_cgpa as gpa,
            v_final_grade as f_grd,
            v_grade_remark as f_rem,
            v_result_status as stat,
            v_att_pct as att,
            v_risk_category as risk
        FROM dual
    ) src
    ON (tgt.student_id = src.s_id)
    WHEN MATCHED THEN
        UPDATE SET 
            tgt.total_marks_obtained = src.tot_obt,
            tgt.max_marks            = src.max_m,
            tgt.overall_percentage   = src.pct,
            tgt.cgpa                 = src.gpa,
            tgt.final_grade          = src.f_grd,
            tgt.grade_remark         = src.f_rem,
            tgt.result_status        = src.stat,
            tgt.attendance_pct       = src.att,
            tgt.risk_category        = src.risk,
            tgt.evaluated_at         = SYSTIMESTAMP
    WHEN NOT MATCHED THEN
        INSERT (
            student_id, total_marks_obtained, max_marks, overall_percentage,
            cgpa, final_grade, grade_remark, result_status, attendance_pct, risk_category, evaluated_at
        ) VALUES (
            src.s_id, src.tot_obt, src.max_m, src.pct,
            src.gpa, src.f_grd, src.f_rem, src.stat, src.att, src.risk, SYSTIMESTAMP
        );

    COMMIT;
END calc_student_grade_proc;
/

-- ----------------------------------------------------------------------------
-- 3. BATCH PROCESSING PROCEDURE: batch_process_student_grades
-- Iterates over all enrolled students and recalculates analytical ranks.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE batch_process_student_grades
IS
    CURSOR c_students IS
        SELECT student_id FROM STUDENTS ORDER BY student_id;
    v_count NUMBER := 0;
BEGIN
    FOR s IN c_students LOOP
        calc_student_grade_proc(s.student_id);
        v_count := v_count + 1;
    END LOOP;

    -- Recalculate College-wide Standard Competition Rank (RANK) and Dense Rank (DENSE_RANK)
    MERGE INTO STUDENT_RESULTS r
    USING (
        SELECT 
            student_id,
            RANK() OVER (ORDER BY overall_percentage DESC) as rk_std,
            DENSE_RANK() OVER (ORDER BY overall_percentage DESC) as rk_dns
        FROM STUDENT_RESULTS
    ) calc
    ON (r.student_id = calc.student_id)
    WHEN MATCHED THEN
        UPDATE SET r.rank_standard = calc.rk_std,
                   r.rank_dense    = calc.rk_dns;

    COMMIT;
    DBMS_OUTPUT.PUT_LINE('Batch grade evaluation complete. Students processed: ' || v_count);
END batch_process_student_grades;
/

-- ----------------------------------------------------------------------------
-- 4. ENTERPRISE PACKAGE: PKG_STUDENT_EVALUATION (Spec & Body)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE PACKAGE PKG_STUDENT_EVALUATION IS
    FUNCTION fn_get_letter_grade(p_score IN NUMBER) RETURN VARCHAR2;
    FUNCTION fn_get_grade_point(p_score IN NUMBER) RETURN NUMBER;
    FUNCTION fn_get_remark(p_score IN NUMBER) RETURN VARCHAR2;
    FUNCTION fn_is_exam_eligible(p_student_id IN VARCHAR2) RETURN VARCHAR2;
    PROCEDURE sp_evaluate_student(p_student_id IN VARCHAR2);
    PROCEDURE sp_evaluate_all;
END PKG_STUDENT_EVALUATION;
/

CREATE OR REPLACE PACKAGE BODY PKG_STUDENT_EVALUATION IS

    FUNCTION fn_get_letter_grade(p_score IN NUMBER) RETURN VARCHAR2 IS
        v_grade VARCHAR2(5);
        v_gp    NUMBER;
        v_rem   VARCHAR2(30);
    BEGIN
        calc_grade_and_points(p_score, v_grade, v_gp, v_rem);
        RETURN v_grade;
    END fn_get_letter_grade;

    FUNCTION fn_get_grade_point(p_score IN NUMBER) RETURN NUMBER IS
        v_grade VARCHAR2(5);
        v_gp    NUMBER;
        v_rem   VARCHAR2(30);
    BEGIN
        calc_grade_and_points(p_score, v_grade, v_gp, v_rem);
        RETURN v_gp;
    END fn_get_grade_point;

    FUNCTION fn_get_remark(p_score IN NUMBER) RETURN VARCHAR2 IS
        v_grade VARCHAR2(5);
        v_gp    NUMBER;
        v_rem   VARCHAR2(30);
    BEGIN
        calc_grade_and_points(p_score, v_grade, v_gp, v_rem);
        RETURN v_rem;
    END fn_get_remark;

    FUNCTION fn_is_exam_eligible(p_student_id IN VARCHAR2) RETURN VARCHAR2 IS
        v_att NUMBER;
    BEGIN
        SELECT attendance_pct INTO v_att FROM STUDENT_ATTENDANCE WHERE student_id = p_student_id;
        IF v_att >= 75.0 THEN
            RETURN 'Y';
        ELSE
            RETURN 'N';
        END IF;
    EXCEPTION
        WHEN NO_DATA_FOUND THEN
            RETURN 'N';
    END fn_is_exam_eligible;

    PROCEDURE sp_evaluate_student(p_student_id IN VARCHAR2) IS
    BEGIN
        calc_student_grade_proc(p_student_id);
    END sp_evaluate_student;

    PROCEDURE sp_evaluate_all IS
    BEGIN
        batch_process_student_grades;
    END sp_evaluate_all;

END PKG_STUDENT_EVALUATION;
/
