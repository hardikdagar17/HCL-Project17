# GradeSight: Student Performance & Attendance Dashboard

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/)
[![Database: Oracle | SQLite](https://img.shields.io/badge/Database-Oracle%2019c%20%7C%20SQLite-orange.svg)](sql/)
[![Power BI Ready](https://img.shields.io/badge/BI-Power%20BI%20Desktop-yellow.svg)](power_bi/)
[![Automated Tests](https://img.shields.io/badge/Tests-Pytest%20Passing-success.svg)](tests/)

**GradeSight** is an enterprise-grade Academic Analytics and Student Retention Management System developed for the **HCL Tech Data Analyst Project** (Domain: HR, Talent & Education).

It unifies academic scores (Internal, Midterm, EndSem across 6 subjects) with class attendance tracking across **500 students** and **5 engineering departments**. The solution integrates automated Python data cleansing, enterprise Oracle PL/SQL grading procedures, and an interactive Power BI Star Schema semantic model.

**Created by Hardik Dagar**

---

## 1. Executive Dashboard Preview

![GradeSight Executive Dashboard](docs/screenshots/01_executive_overview.png)

*Figure 1: GradeSight Interactive Web Portal & Power BI Simulation featuring Executive KPI ribbon, 10-Point Grade Distribution, Risk Matrix Donut, and Departmental Pass Rate Comparisons.*

---

## 2. Business Problem Statement

Higher education institutions and corporate training programs struggle with disconnected data silos:
1. **The Attendance vs. Academic Disconnect:** Institutions enforce a mandatory **75% minimum attendance rule** for exam eligibility. However, attendance is tracked on biometric sensors or LMS logs while test marks reside in separate faculty grading systems.
2. **Late Intervention:** Faculty only identify failing students *after* end-semester grade declarations, missing the window for remedial classes or attendance condonations.
3. **Data Quality Hazards:** Real-world submissions contain absent marks (`"AB"`, blank values), duplicates, out-of-range scores, and inconsistent departmental abbreviations.
4. **Merit & Ranking Disputes:** When multiple students obtain identical cumulative scores, lack of a standardized ranking policy (such as Standard Competition Ranking `RANK()` vs `DENSE_RANK()`) creates friction in topper identification.

**GradeSight solves this** by automating ingestion, data hygiene enforcement, batch grade evaluation, rank calculation with tie handling, and multi-quadrant risk stratification.

---

## 3. End-to-End System Architecture

```mermaid
flowchart TD
    subgraph Data_Sources ["Raw Academic Data Sources"]
        A1["students_raw.csv (508 rows)"]
        A2["attendance_raw.csv (508 rows)"]
        A3["marks_raw.csv (3012 rows)"]
        A4["attendance_monthly_raw.csv"]
    end

    subgraph Data_Cleaning ["Step 1: Python Cleaning & Quality Audit"]
        B1["python/cleaning.py"]
        B2["Deduplication by Primary Keys"]
        B3["Absent Exam Policy: Mark=0, Flag=Absent, Count=Fail"]
        B4["Boundary Clipping (Marks [0-100], Attendance [0-100%])"]
        B5["Audit Log: data/processed/data_quality_log.csv (144 fixes)"]
    end

    subgraph Evaluation_Engine ["Step 2 & 3: Evaluation & Grading Engines"]
        C1["python/data_pipeline.py"]
        C2["10-Point Grading Scale (A+ down to F)"]
        C3["Standard Competition Ranking: RANK() vs DENSE_RANK()"]
        C4["Four-Quadrant Risk Matrix Engine"]
        C5["sql/oracle/03_grade_procedure.sql (PL/SQL Package)"]
        C6["sql/run_sql_procedure.py (SQLite Verification Engine)"]
    end

    subgraph Verification ["Validation & Acceptance"]
        D1["tests/hand_check_20_students.csv (20 Benchmark Students)"]
        D2["tests/test_grade_hand_check.py (Pytest Suite - 100% Concordance)"]
        D3["docs/HAND_CHECK_REPORT.md"]
    end

    subgraph BI_Presentation ["Step 4 & 5: Visual Analytics & Reporting"]
        E1["Power BI Star Schema Tables (power_bi/data/)"]
        E2["power_bi/dax_measures.dax (DAX Measures Library)"]
        E3["dashboard_app.py (Interactive Web Dashboard)"]
        E4["docs/demo/dashboard_demo.webm (Walkthrough Video)"]
    end

    Data_Sources --> B1
    B1 --> B2 & B3 & B4 --> B5
    B1 --> C1 & C6
    C1 --> C2 & C3 & C4
    C6 --> C5
    C1 & C6 --> D1 --> D2 --> D3
    C1 --> E1 --> E2
    C1 --> E3 --> E4
```

---

## 4. Star Schema Architecture

The analytical model follows a multi-fact **Star Schema** optimized for high-performance Power BI reporting:

```mermaid
erDiagram
    DIM_STUDENT ||--o{ FACT_MARKS : "enrolled in (StudentID)"
    DIM_SUBJECT ||--o{ FACT_MARKS : "assessed in (SubjectCode)"
    DIM_STUDENT ||--o{ FACT_ATTENDANCE : "tracked for (StudentID)"
    DIM_DEPARTMENT ||--o{ DIM_STUDENT : "belongs to (Department)"
    DIM_DATE ||--o{ FACT_ATTENDANCE : "logged in (MonthID)"

    DIM_STUDENT {
        string StudentID PK
        string StudentName
        string Gender
        string Department FK
        string Section
        string Semester
    }

    DIM_SUBJECT {
        string SubjectCode PK
        string SubjectName
        int Credits
    }

    DIM_DEPARTMENT {
        int DepartmentID PK
        string DepartmentName
        string FacultyHead
    }

    DIM_DATE {
        int MonthID PK
        string MonthName
        string AcademicYear
        string Semester
        int WorkingDays
    }

    FACT_MARKS {
        int MarkFactID PK
        string StudentID FK
        string SubjectCode FK
        float InternalMarks
        float MidtermMarks
        float EndSemMarks
        float TotalMarks
        string Grade
        float GradePoint
        boolean IsSubjectPass
        boolean IsAbsent
    }

    FACT_ATTENDANCE {
        int AttendanceFactID PK
        string StudentID FK
        int TotalClasses
        int ClassesAttended
        float AttendancePercentage
        boolean IsExamEligible
        string AttendanceStatus
    }
```

Detailed schema diagram image available at [`docs/diagrams/star_schema.png`](docs/diagrams/star_schema.png).

---

## 5. Technology Stack

- **Data Ingestion & Cleaning:** Python 3.10+, Pandas, NumPy
- **Database & Stored Logic:** Oracle 19c PL/SQL (DDL, Stored Procedure, Package, CTEs, Window Functions), SQLite
- **Automated Testing & Audit:** Pytest, Custom Audit Logger (`data_quality_log.csv`)
- **Business Intelligence & DAX:** Microsoft Power BI Desktop, DAX Studio
- **Web Dashboard & Automation:** Python HTTP Server, HTML5/CSS3, Chart.js, Playwright (Chromium)

---

## 6. Key Performance Indicators (KPI) Dictionary

| KPI Name | Formula | Source Entity & Field | DAX Measure | Target |
| :--- | :--- | :--- | :--- | :---: |
| **Pass Rate (%)** | Passed Students / Total Students &times; 100 | `Fact_Marks[ResultStatus]` | `DIVIDE([Total Passed], [Total Students], 0)` | &ge; 85.0% |
| **Class Average Score** | Mean of `OverallPercentage` | `Student_Summary[OverallPercentage]` | `AVERAGE('Student_Summary'[OverallPercentage])` | &ge; 65.0% |
| **Class Average GPA** | Weighted sum of (Grade Point &times; Credits) / Total Credits | `Student_Summary[GPA]` | `AVERAGE('Student_Summary'[GPA])` | &ge; 6.80 |
| **Average Attendance** | Mean of `AttendancePercentage` | `Fact_Attendance[AttendancePercentage]` | `AVERAGE('Fact_Attendance'[AttendancePercentage])` | &ge; 75.0% |
| **Exam-Eligible %** | Students with Attendance &ge; 75.0% / Total &times; 100 | `Fact_Attendance[AttendancePercentage]` | `DIVIDE([Exam Eligible], [Total Students], 0)` | &ge; 70.0% |
| **At-Risk Count** | Students with Risk Category &ne; "Safe / Good Standing" | `Student_Summary[RiskCategory]` | `CALCULATE(COUNTROWS('Student_Summary'), [Risk] <> "Safe")` | Min |
| **Standard College Rank** | Standard Competition Ranking (`1224`, ties share rank) | `Student_Summary[OverallPercentage]` | `RANKX(ALL('Student_Summary'), [Score], , DESC, Skip)` | Top |
| **Dense College Rank** | Dense Ranking (`1223`, ties share rank, next not skipped) | `Student_Summary[OverallPercentage]` | `RANKX(ALL('Student_Summary'), [Score], , DESC, Dense)` | Top |

---

## 7. Edge-Case Handling & Hand-Check Verification

### 7.1 Key Edge Cases Resolved:
1. **Absent Examination Marks (`"AB"` / Blank):** Raw score is converted to `0.0`, tagged with `IsAbsent = True`, awarded letter grade `F` (0.0 GP), and counted as a failed subject. Even if overall score across remaining subjects exceeds 40%, the student is marked as **Failed**.
2. **Attendance Cutoff Boundaries:** Exactly `75.0%` attendance grants exam eligibility; `74.0%` attendance triggers debarment and places the student into **Attendance Risk**.
3. **Rank Tie Handling:**
   - Evaluated using both **Standard Competition Ranking (`RANK()`)** and **Dense Ranking (`DENSE_RANK()`)**.
   - *Example:* In Information Technology, `STU2024016` (Shaurya Kulkarni) and `STU2024097` (Garima Reddy) both achieved **95.00%** and **10.00 GPA**. Under `RANK()`, both share **Rank 1 in IT** and **Rank 2 College-Wide**, skipping Rank 3.
4. **Strict Boundary Non-Rounding:** A score of `79.83%` strictly receives Grade `B+` (cannot round up to `A`). A score of `89.83%` strictly receives Grade `A` (cannot round up to `A+`).

### 7.2 20-Student Hand-Check Acceptance:
- **Benchmark Dataset:** [`tests/hand_check_20_students.csv`](tests/hand_check_20_students.csv)
- **Pytest Suite:** [`tests/test_grade_hand_check.py`](tests/test_grade_hand_check.py)
- **Result:** **9 passed in 2.25s (100% concordance across Manual Hand-Check, Python Pipeline, and SQLite PL/SQL Simulation)**. Full report: [`docs/HAND_CHECK_REPORT.md`](docs/HAND_CHECK_REPORT.md).

---

## 8. Key Analytical Findings (500-Student Final Dataset)

1. **The 38% "Attendance Illusion":** While the academic pass rate is high at **85.40%**, **242 students (48.40%)** failed to meet the 75% attendance threshold. Critically, **190 students (38.0%)** belong to the *Attendance Risk* category — passing their courses with an average score of 74.2%, but facing exam debarment solely due to attendance deficits.
2. **Departmental Polarization:** **Civil Engineering** led the college with a **92.71% pass rate** and 7.12 average GPA. Conversely, **Electronics & Communication (ECE)** recorded the lowest pass rate (**77.27%**), accounting for 34.2% of all student failures.
3. **Curriculum Bottlenecks:** **CS306 (Cloud Computing)** had the highest failure rate at **6.40%** (32 failures), followed by **CS303 (Operating Systems)** at **5.60%** (28 failures). Together, they generated 41.7% of all arrears.
4. **Critical Risk Cohort:** **52 students (10.40%)** suffer from dual academic and attendance deficits (<75% attendance + <50% score/fails), requiring dean-level intervention.
5. **Gender Performance Patterns:** Female students recorded **76.40% average attendance** (+3.19% higher than male peers at 73.21%) and a **7.03 average GPA**.

Full strategic analysis and recommendations: [`docs/INSIGHTS_SUMMARY.md`](docs/INSIGHTS_SUMMARY.md).

---

## 9. Visual Gallery

| View | Screenshot | Description |
| :--- | :---: | :--- |
| **Executive Overview** | [View](docs/screenshots/01_executive_overview.png) | High-level KPI ribbon, 10-point grade distribution, risk donut, and departmental comparison. |
| **Pass Rate & Drill-Down** | [View](docs/screenshots/02_drilldown_view.png) | Hierarchical drill-down: Department &rarr; Class Section &rarr; Individual Student Roster. |
| **Academic Toppers** | [View](docs/screenshots/03_toppers_view.png) | Department toppers with tie badges and Top 20 College Merit Leaderboard. |
| **Low-Attendance List** | [View](docs/screenshots/04_low_attendance_registry.png) | Actionable list of 242 students below 75% attendance, sorted lowest first with admin actions. |
| **Risk Scatter Plot** | [View](docs/screenshots/05_risk_scatter.png) | Four-quadrant correlation plot with 75% attendance and 40% pass benchmark lines. |

---

## 10. Repository Folder Structure

```text
HCL Project/
├── data/
│   ├── raw/                                  # Raw synthetic data with injected anomalies
│   │   ├── students_raw.csv                  # 508 student rows (with duplicates, nulls, casing)
│   │   ├── marks_raw.csv                     # 3,012 exam rows (with AB marks, out-of-range)
│   │   ├── attendance_raw.csv                # 508 attendance rows (with >100% attendance)
│   │   └── attendance_monthly_raw.csv        # 2,000 monthly attendance records (4 months)
│   └── processed/                            # Production-cleaned analytical datasets
│       ├── academic_records.db               # SQLite database simulating Oracle PL/SQL schema
│       ├── data_quality_log.csv              # Audit trail of all 144 cleaned data issues
│       ├── low_attendance_list.csv           # 242 students < 75% attendance, sorted lowest first
│       ├── student_performance_summary.csv   # Consolidated 500-student summary with GPA & Ranks
│       └── student_detailed_scores.csv       # 3,000 granular student-subject score records
├── python/
│   ├── data_generator.py                     # Realistic raw dataset generator with fixed seed (42)
│   ├── cleaning.py                           # Cleansing engine enforcing absent & clipping rules
│   └── data_pipeline.py                      # Core merge, grading, GPA, ranking & Power BI export
├── notebooks/
│   └── 01_cleaning_eda.ipynb                 # Jupyter Notebook: Data hygiene audit & EDA
├── sql/
│   ├── oracle/                               # Production Oracle 19c PL/SQL Package & Scripts
│   │   ├── 01_ddl.sql                        # DDL: Tables, constraints, checks, indexes
│   │   ├── 02_load.sql                       # SQL*Loader control files & bulk insert scripts
│   │   ├── 03_grade_procedure.sql            # Procedures, cursor batch engine, PKG_STUDENT_EVALUATION
│   │   ├── 04_queries.sql                    # 10 advanced queries (CTEs, Window Functions, Ties)
│   │   └── 05_views.sql                      # Views: vw_pass_rate, vw_toppers, vw_low_attendance
│   ├── student_grade_procedure.sql           # Base Oracle PL/SQL script
│   └── run_sql_procedure.py                  # Python-SQLite verification harness
├── power_bi/
│   ├── data/                                 # Ready-to-import Star Schema tables
│   │   ├── Dim_Student.csv                   # Student demographic dimension
│   │   ├── Dim_Subject.csv                   # Course catalog dimension
│   │   ├── Dim_Department.csv                # Departmental organization dimension
│   │   ├── Dim_Date.csv                      # Academic calendar dimension
│   │   ├── Fact_Marks.csv                    # Granular examination transaction fact
│   │   └── Fact_Attendance.csv               # Attendance tracking fact
│   ├── dax_measures.dax                      # Production DAX library (Standard & Dense Rank, KPIs)
│   └── PowerBI_Dashboard_Guide.md            # Step-by-step click-by-click PBIX setup guide
├── tests/
│   ├── hand_check_20_students.csv            # 20 hand-calculated benchmark student ground truth
│   └── test_grade_hand_check.py              # Pytest suite verifying 100% concordance
├── docs/
│   ├── DATA_QUALITY_REPORT.md                # Before/After counts, anomaly breakdown & absent policy
│   ├── HAND_CHECK_REPORT.md                  # Comprehensive 20-student reconciliation report
│   ├── PROBLEM_STATEMENT_AND_KPIs.md         # Problem background & comprehensive KPI dictionary
│   ├── INSIGHTS_SUMMARY.md                   # 6 key findings from final data & strategic actions
│   ├── diagrams/
│   │   └── star_schema.png                   # High-resolution Star Schema architecture diagram
│   ├── screenshots/                          # Full-page high-definition dashboard captures
│   │   ├── 01_executive_overview.png
│   │   ├── 02_drilldown_view.png
│   │   ├── 02b_drilldown_students.png
│   │   ├── 03_toppers_view.png
│   │   ├── 04_low_attendance_registry.png
│   │   └── 05_risk_scatter.png
│   └── demo/
│       ├── dashboard_demo.webm               # Recorded walkthrough video of web dashboard
│       └── DEMO_SCRIPT.md                    # 3.5-minute video narration script for PBIX demo
├── scripts/
│   └── capture_screenshots_and_demo.py       # Playwright automation script
├── dashboard_app.py                          # Live interactive dashboard web server
├── requirements.txt                          # Python dependencies
├── Makefile                                  # One-command execution makefile
├── run.sh                                    # Bash run script
├── run.bat                                   # Windows one-command batch script
├── .gitignore                                # Git ignore configuration
├── LICENSE                                   # MIT License
└── README.md                                 # Project documentation
```

---

## 11. Quickstart & Execution Guide

### Prerequisites
- Python 3.10 or higher
- Git

### One-Command Setup & Execution
Clone the repository and run the end-to-end pipeline:

#### On Windows (PowerShell / CMD):
```powershell
# 1. Clone repository
git clone https://github.com/hardikdagar17/HCL-Project17.git
cd HCL-Project17

# 2. Run end-to-end pipeline (or use run.bat)
python python/data_pipeline.py
python sql/run_sql_procedure.py
python -m pytest tests/test_grade_hand_check.py -v

# 3. Launch interactive web dashboard
python dashboard_app.py
```

#### On Linux / macOS (or Git Bash):
```bash
chmod +x run.sh
./run.sh
```
Or using Make:
```bash
make all
```

Open your browser at `http://localhost:8050` to interact with the dashboard.

---

## 12. Deliverables Checklist Mapped to Project Brief

| Item / Requirement | Deliverable File | Status | Notes |
| :--- | :--- | :---: | :--- |
| **Problem Statement & KPIs** | [`docs/PROBLEM_STATEMENT_AND_KPIs.md`](docs/PROBLEM_STATEMENT_AND_KPIs.md) | [x] **Done** | Complete KPI dictionary with formulas, DAX & SQL expressions |
| **Data Generation & Cleaning** | [`python/data_generator.py`](python/data_generator.py), [`python/cleaning.py`](python/cleaning.py) | [x] **Done** | 500 students, 6 subjects, monthly attendance, seed=42, 144 fixes logged |
| **Data Quality Report & Log** | [`docs/DATA_QUALITY_REPORT.md`](docs/DATA_QUALITY_REPORT.md), [`data/processed/data_quality_log.csv`](data/processed/data_quality_log.csv) | [x] **Done** | Before/after counts, absent exam policy documented |
| **20-Student Hand Check** | [`tests/hand_check_20_students.csv`](tests/hand_check_20_students.csv), [`docs/HAND_CHECK_REPORT.md`](docs/HAND_CHECK_REPORT.md) | [x] **Done** | 20 edge cases: absent, <75% attendance, ties, boundary marks |
| **Hand-Check Pytest Suite** | [`tests/test_grade_hand_check.py`](tests/test_grade_hand_check.py) | [x] **Done** | 9 passing unit tests verifying 100% concordance |
| **Low-Attendance List** | [`data/processed/low_attendance_list.csv`](data/processed/low_attendance_list.csv) | [x] **Done** | 242 students < 75%, sorted lowest first with risk category |
| **Oracle PL/SQL Solution** | [`sql/oracle/`](sql/oracle/) (`01_ddl.sql` to `05_views.sql`) | [x] **Done** | DDL, Load scripts, Grade procedure/package, 10 queries, 4 views |
| **SQLite Verification Engine** | [`sql/run_sql_procedure.py`](sql/run_sql_procedure.py) | [x] **Done** | SQLite simulation running batch procedure & rank updates |
| **Star Schema & ER Diagram** | [`docs/diagrams/star_schema.png`](docs/diagrams/star_schema.png), Mermaid in README | [x] **Done** | Fact_Marks, Fact_Attendance, Dim_Student, Dim_Subject, Dim_Dept, Dim_Date |
| **Power BI Ready CSVs** | [`power_bi/data/`](power_bi/data/) | [x] **Done** | Exported dimensions and facts ready for PBI ingestion |
| **DAX Measures Library** | [`power_bi/dax_measures.dax`](power_bi/dax_measures.dax) | [x] **Done** | Standard Rank, Dense Rank, Topper flags, Pass rate, Risk counts |
| **Power BI Build Guide** | [`power_bi/PowerBI_Dashboard_Guide.md`](power_bi/PowerBI_Dashboard_Guide.md) | [x] **Done** | Exact click-by-click steps for data import, model, slicers, drillthrough |
| **Interactive Web Dashboard** | [`dashboard_app.py`](dashboard_app.py) | [x] **Done** | KPIs, slicers, drill-down (dept->sec->student), toppers, low-attendance |
| **Playwright Screenshots** | [`docs/screenshots/`](docs/screenshots/) | [x] **Done** | 6 high-definition captures visually verified |
| **Demo Walkthrough Video** | [`docs/demo/dashboard_demo.webm`](docs/demo/dashboard_demo.webm) | [x] **Done** | Recorded walkthrough of web dashboard |
| **Video Narration Script** | [`docs/demo/DEMO_SCRIPT.md`](docs/demo/DEMO_SCRIPT.md) | [x] **Done** | 3.5-minute script for user's Power BI demo recording |
| **Key Insights & Recommendations** | [`docs/INSIGHTS_SUMMARY.md`](docs/INSIGHTS_SUMMARY.md) | [x] **Done** | 6 findings with real numbers + 4 institutional recommendations |
| **Build Power BI (.pbix)** | Power BI Desktop Application | [ ] *Needs Hardik* | PBIX binary must be assembled in Desktop following the guide |
| **Record Power BI Video** | Screen recording software | [ ] *Needs Hardik* | Record narration using [`docs/demo/DEMO_SCRIPT.md`](docs/demo/DEMO_SCRIPT.md) |
| **GitHub Repository Push** | [`https://github.com/hardikdagar17/HCL-Project17`](https://github.com/hardikdagar17/HCL-Project17) | [x] **Done** | Committed in logical commits and pushed to main |

---

## 13. License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Developed with academic rigor by Hardik Dagar for HCL Tech Data Analyst Project.**
