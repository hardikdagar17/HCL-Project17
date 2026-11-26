# GradeSight: 20-Student Hand-Check Verification Report

**Project:** GradeSight — Student Performance & Attendance Dashboard  
**Domain:** HR & Education Analytics | HCL Tech Data Analyst Project  
**Author:** Hardik Dagar  
**Audit Date:** November 2026  
**Status:**  **100% Passed (Concordance across Hand Check, Python Pipeline & Oracle PL/SQL Engine)**  
**Benchmark Artifact:** [`tests/hand_check_20_students.csv`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/tests/hand_check_20_students.csv)  
**Automated Pytest Suite:** [`tests/test_grade_hand_check.py`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/tests/test_grade_hand_check.py)

---

## 1. Executive Summary

To satisfy strict academic accreditation and enterprise audit requirements, automated evaluation pipelines must be rigorously validated against independent, manual hand calculations. 

A deterministic benchmark cohort of **20 students** (`STU2024001` through `STU2024020`) was hand-calculated across every edge case:
1. **Grading scale boundary thresholds:** 39.0% (Fail), 40.0% (D Pass), 50.0% (C), 60.0% (B), 70.0% (B+), 79.83% vs 80.0% (A boundary), 89.83% vs 90.0% (A+ boundary).
2. **Absenteeism handling:** Unexcused absence (`"AB"`) converted to 0.0, awarded Grade `F`, and designated as academic failure.
3. **Attendance eligibility cutoffs:** 75.0% threshold (74.0% Ineligible vs 75.0% Eligible).
4. **Rank tie resolution:** Verification of **Standard Competition Ranking (`RANK()`)** where ties share rank and trailing ranks are skipped.
5. **Multi-quadrant risk classification:** Safe, Attendance Risk, Academic Risk, and Critical Risk.

All 20 benchmark records achieved **100% agreement** across manual hand calculations, the Python pipeline (`python/data_pipeline.py`), and the SQLite PL/SQL stored procedure engine (`sql/run_sql_procedure.py`).

---

## 2. 20-Student Hand-Check Reconciliation Table

| Student ID | Student Name | Department | Total Marks (600) | Overall % | GPA | Letter Grade | Result Status | Attendance % | Risk Category | Overall Rank | Tested Edge Case | Hand-Check Concordance |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :--- | :---: |
| **STU2024001** | Vivaan Yadav | ECE | 540.0 | 90.00% | 10.00 | **A+** | Passed | 95.0% | Safe / Good Standing | 17 | Boundary Mark (90.0% A+) |  Match |
| **STU2024002** | Jyoti Malhotra | Civil | 480.0 | 80.00% | 9.00 | **A** | Passed | 88.0% | Safe / Good Standing | 78 | Boundary Mark (80.0% A) / Tie Candidate |  Match |
| **STU2024003** | Aditya Sharma | CSE | 420.0 | 70.00% | 8.00 | **B+** | Passed | 82.0% | Safe / Good Standing | 187 | Boundary Mark (70.0% B+) |  Match |
| **STU2024004** | Sakshi Sharma | Civil | 360.0 | 60.00% | 7.00 | **B** | Passed | 78.0% | Safe / Good Standing | 336 | Boundary Mark (60.0% B) |  Match |
| **STU2024005** | Suraj Kulkarni | Mech | 300.0 | 50.00% | 6.00 | **C** | Passed | 76.0% | Safe / Good Standing | 433 | Boundary Mark (50.0% C) |  Match |
| **STU2024006** | Neha Rathore | CSE | 240.0 | 40.00% | 5.00 | **D** | Passed | 80.0% | Academic Risk | 481 | Boundary Mark (40.0% D Pass, Overall <50%) |  Match |
| **STU2024007** | Deepak Singh | IT | 389.0 | 64.83% | 6.05 | **B** | **Failed** | 85.0% | Academic Risk | 260 | Boundary Fail (39.0 in CS301 < 40 Pass Mark) |  Match |
| **STU2024008** | Deepak Malhotra | CSE | 480.0 | 80.00% | 8.80 | **A** | Passed | 88.0% | Safe / Good Standing | 78 | Rank Tie Candidate (Shares Rank 78) |  Match |
| **STU2024009** | Kavita Pandey | ECE | 480.0 | 80.00% | 8.85 | **A** | Passed | 84.0% | Safe / Good Standing | 78 | Rank Tie Candidate (Shares Rank 78) |  Match |
| **STU2024010** | Yash Malhotra | Mech | 445.0 | 74.17% | 8.00 | **B+** | Passed | 62.0% | **Attendance Risk** | 137 | Low Attendance (< 75% cutoff, Academics OK) |  Match |
| **STU2024011** | Rishabh Pandey | ECE | 309.0 | 51.50% | 5.45 | **C** | **Failed** | 80.0% | Academic Risk | 422 | Absent Mark (`AB` in EndSem CS301 -> 0, Fail) |  Match |
| **STU2024012** | Aditya Agarwal | IT | 236.0 | 39.33% | 2.25 | **F** | **Failed** | 55.0% | **Critical Risk** | 485 | Critical Dual Arrear (Att 55% + Fail/Low Score) |  Match |
| **STU2024013** | Rudra Shukla | CSE | 530.0 | 88.33% | 9.30 | **A** | Passed | 94.0% | Safe / Good Standing | 30 | Safe High Achiever (>85% score & attendance) |  Match |
| **STU2024014** | Saloni Dubey | ECE | 251.0 | 41.83% | 4.00 | **D** | **Failed** | 86.0% | Academic Risk | 478 | Single Subject Arrear (Score 38.0 in CS301) |  Match |
| **STU2024015** | Meera Agarwal | ECE | 479.0 | 79.83% | 8.85 | **B+** | Passed | 82.0% | Safe / Good Standing | 83 | Strict Boundary: 79.83% cannot round up to A |  Match |
| **STU2024016** | Shaurya Kulkarni | IT | 570.0 | 95.00% | 10.00 | **A+** | Passed | 98.0% | Safe / Good Standing | 2 | Top Department Performer (Rank 2 Overall) |  Match |
| **STU2024017** | Neha Dagar | Civil | 539.0 | 89.83% | 9.85 | **A** | Passed | 90.0% | Safe / Good Standing | 19 | Strict Boundary: 89.83% cannot round up to A+ |  Match |
| **STU2024018** | Rajesh Trivedi | CSE | 409.0 | 68.17% | 7.30 | **B** | Passed | 75.0% | Safe / Good Standing | 217 | Exact Attendance Threshold: 75.0% Eligible |  Match |
| **STU2024019** | Gaurav Reddy | ECE | 409.0 | 68.17% | 7.30 | **B** | Passed | 74.0% | **Attendance Risk** | 217 | Attendance Cutoff: 74.0% Ineligible (< 75%) |  Match |
| **STU2024020** | Muskan Goyal | ECE | 278.0 | 46.33% | 2.85 | **D** | **Failed** | 80.0% | Academic Risk | 455 | Multiple Failed Subjects (3 Subject Arrears) |  Match |

---

## 3. Analysis of Critical Edge Cases

### 3.1 Standard Competition Ranking vs. Dense Ranking
In academic institutions, when multiple students obtain identical total marks, awarding equal ranks without skipping subsequent positions distorts true percentile representation.
- **Student Cohort A (Score 80.00%):** `STU2024002`, `STU2024008`, and `STU2024009` each achieved 480.0 / 600 marks.
  - Under `RANK()` (Standard Competition Ranking, `1224`), all three share **Rank 78**. The subsequent student receives **Rank 81** (Ranks 79 and 80 are skipped).
  - Under `DENSE_RANK()` (`1223`), all three share **DenseRank 52**, and the next student receives **DenseRank 53**.
  - Both values are computed and stored, with `RANK()` selected as the primary executive institutional rank.
- **Student Cohort B (Score 68.17%):** `STU2024018` and `STU2024019` each achieved 409.0 marks and share **Rank 217**.

### 3.2 Strict 10-Point Grading Boundary Non-Rounding
Institutions require strict floor boundary validation without premature mathematical rounding:
- `STU2024015` scored **79.83%**. While mathematically close to 80.0%, assigning Grade `A` would violate policy. The system strictly awards **B+** (`Very Good`, GP 8.0).
- `STU2024017` scored **89.83%**. The system strictly awards **A** (`Excellent`, GP 9.0) rather than `A+`.

### 3.3 Zero-Condonation Single Subject Arrear Rule
- `STU2024007` scored 389.0 marks (64.83% overall average), but earned 39.0 in CS301 (1 mark below the 40-mark pass mark).
- Even with an overall average in the first-class range, the student is marked as **Failed** and placed into **Academic Risk**.

### 3.4 Unexcused Exam Absence (`IsAbsent = True`)
- `STU2024011` was absent from the EndSem examination in CS301 (`"AB"`).
- The pipeline set the marks to `0.0`, letter grade to `F`, and overall result status to **Failed**.

### 3.5 Attendance Threshold Bifurcation (75.0% vs 74.0%)
- `STU2024018` attended 75 out of 100 classes (**75.0%**) -> Exam Eligible (`IsExamEligible = True`).
- `STU2024019` attended 74 out of 100 classes (**74.0%**) -> Exam Ineligible (`IsExamEligible = False`), placed in **Attendance Risk**.

---

## 4. Test Execution & Automated Verification Evidence

The pytest test suite [`tests/test_grade_hand_check.py`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/tests/test_grade_hand_check.py) executed 9 test functions with 100% pass rate:

```text
============================= test session starts =============================
platform win32 -- Python 3.14.0, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Hardik Dagar\OneDrive\Documents\3rd sem\HCL Project
collected 9 items

tests/test_grade_hand_check.py::test_hand_check_count PASSED             [ 11%]
tests/test_grade_hand_check.py::test_python_pipeline_matches_hand_check PASSED [ 22%]
tests/test_grade_hand_check.py::test_sql_procedure_matches_hand_check PASSED [ 33%]
tests/test_grade_hand_check.py::test_python_and_sql_procedure_perfect_concordance PASSED [ 44%]
tests/test_grade_hand_check.py::test_edge_case_absent_mark PASSED        [ 55%]
tests/test_grade_hand_check.py::test_edge_case_low_attendance PASSED     [ 66%]
tests/test_grade_hand_check.py::test_edge_case_critical_risk PASSED      [ 77%]
tests/test_grade_hand_check.py::test_edge_case_rank_tie_standard_competition PASSED [ 88%]
tests/test_grade_hand_check.py::test_edge_case_boundary_marks PASSED     [100%]

======================== 9 passed in 2.25s =========================
```

---

## 5. Acceptance Criteria Checklist Status

- [x] **Criterion 1:** Grades match the hand-check for 20 students across Python and PL/SQL procedure engines.
- [x] **Criterion 2:** Low-attendance list produced ([`data/processed/low_attendance_list.csv`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/data/processed/low_attendance_list.csv)).
- [x] **Criterion 3:** Pass rate and topper views exist with tie handling.
