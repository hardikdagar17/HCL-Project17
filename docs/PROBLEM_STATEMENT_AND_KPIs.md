# GradeSight: Problem Statement & KPI Specification Dictionary

**Project:** GradeSight — Student Performance & Attendance Dashboard  
**Domain:** HR & Education Analytics | HCL Tech Data Analyst Project  
**Author:** Hardik Dagar  
**Status:** Approved & Implemented  

---

## 1. Problem Statement

### 1.1 Background & Industry Context
In both higher education institutions and enterprise corporate training divisions (HR learning & development), monitoring student and trainee performance is fraught with data fragmentation. Academic scores (Internal tests, Midterms, EndSem examinations) reside in separate departmental spreadsheets or grading portals, while biometric class attendance is logged independently.

Faculty deans, department heads, and academic mentors often face significant operational bottlenecks:
1. **Delayed Intervention:** Risk identification typically occurs only *after* end-semester grade declarations, rendering remedial classes and attendance condonation warnings ineffective.
2. **Attendance vs. Performance Disconnect:** Institutions enforce a mandatory minimum attendance threshold (75% rule). Students below 75% are ineligible for semester exams. However, manual cross-referencing between low attendance and failing grades is prone to clerical oversight.
3. **Data Hygiene Vulnerabilities:** Raw academic submissions frequently suffer from absent examination marks (`AB`, blank entries), out-of-range numerical scores, duplicate records, and inconsistent naming conventions across departments.
4. **Ranking & Merit Ambiguities:** In competitive cohorts, equal cumulative marks frequently lead to ties. Without standard competition ranking (`RANK()` vs `DENSE_RANK()`), merit lists and department topper designations become disputed.

### 1.2 The GradeSight Solution
GradeSight delivers an automated, enterprise-grade analytical solution:
- **Python Data Cleaning & Pipeline:** Ingests raw multi-source data, enforces strict business rules for absent records (mark = 0, fail flag), clips anomalies, deduplicates records, and audits all transformations.
- **Oracle PL/SQL Analytical Engine:** Automates batch grade evaluation, CGPA calculation, exam eligibility enforcement, and analytical window functions.
- **Power BI Multi-Dimensional Semantic Model:** Employs an optimized **Star Schema** with robust DAX measures, dynamic slicers, drill-down capabilities (Department -> Class -> Student), risk matrix scatter plots, and topper leaderboards.

---

## 2. Key Performance Indicators (KPI) Specification Dictionary

| KPI Name | Business Definition & Formula | Source Entities & Columns | Power BI DAX Expression | Oracle PL/SQL / SQL Expression | Benchmark / Target |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Pass Rate (%)** | Percentage of evaluated students who passed all enrolled subjects (0 arrears) and maintained GPA >= 5.0. | `Fact_Marks`, `Dim_Student`<br>`[ResultStatus]` | `DIVIDE(CALCULATE(COUNTROWS(Fact_Attendance), Fact_Attendance[ResultStatus] = "Passed"), COUNTROWS(Fact_Attendance), 0)` | `ROUND(AVG(CASE WHEN result_status = 'Passed' THEN 1.0 ELSE 0.0 END) * 100, 2)` | Target >= 85.0% |
| **Class Average Score (%)** | Mean percentage score obtained by students across all 6 enrolled academic subjects. | `Fact_Marks`<br>`[TotalMarks]`, `[MaxPossibleMarks]` | `AVERAGE(Student_Summary[OverallPercentage])` | `ROUND(AVG(overall_percentage), 2)` | Target >= 65.0% |
| **Class Average GPA** | Cumulative Grade Point Average weighted by subject credit weightings on a 10-point scale. | `Fact_Marks`<br>`[GradePoint]`, `[Credits]` | `AVERAGE(Student_Summary[GPA])` | `ROUND(AVG(cgpa), 2)` | Target >= 6.80 |
| **Average Attendance Rate (%)** | Mean percentage of total scheduled classes attended across the 4-month semester. | `Fact_Attendance`<br>`[ClassesAttended]`, `[TotalClasses]` | `AVERAGE(Fact_Attendance[AttendancePercentage])` | `ROUND(AVG(attendance_pct), 2)` | Target >= 75.0% |
| **Exam-Eligible %** | Proportion of students meeting or exceeding the university statutory 75% attendance threshold. | `Fact_Attendance`<br>`[AttendancePercentage]` | `DIVIDE(CALCULATE(COUNTROWS(Fact_Attendance), Fact_Attendance[AttendancePercentage] >= 75.0), COUNTROWS(Fact_Attendance), 0)` | `ROUND(AVG(CASE WHEN attendance_pct >= 75.0 THEN 1.0 ELSE 0.0 END) * 100, 2)` | Target >= 70.0% |
| **At-Risk Students Count** | Total number of students falling into non-safe categories (Critical Risk, Academic Risk, or Attendance Risk). | `Student_Summary`<br>`[RiskCategory]` | `CALCULATE(COUNTROWS(Student_Summary), Student_Summary[RiskCategory] <> "Safe / Good Standing")` | `COUNT(CASE WHEN risk_category <> 'Safe / Good Standing' THEN 1 END)` | Minimization (< 50%) |
| **Critical Risk Cohort** | Students suffering from both low attendance (<75%) AND academic arrears / failing score (<50%). | `Fact_Attendance`<br>`[RiskCategory]` | `CALCULATE(COUNTROWS(Student_Summary), Student_Summary[RiskCategory] = "Critical Risk (Acad + Att)")` | `SUM(CASE WHEN risk_category = 'Critical Risk (Acad + Att)' THEN 1 ELSE 0 END)` | Zero Tolerance (< 10%) |
| **Department Topper List** | Student(s) with the highest percentage in each department, handling ties via window ranking. | `Dim_Department`, `Dim_Student`, `STUDENT_RESULTS` | `CALCULATE(SELECTEDVALUE(Dim_Student[StudentName]), FILTER(Dim_Student, [RankInDept] = 1))` | `RANK() OVER (PARTITION BY s.department ORDER BY r.overall_percentage DESC, r.cgpa DESC)` | Rank 1 per Department |
| **College Rank (Standard)** | Standard competition ranking (1224) where equal total scores share a rank and subsequent ranks are skipped. | `STUDENT_RESULTS`<br>`[overall_percentage]` | `RANKX(ALL(Student_Summary), Student_Summary[OverallPercentage], , DESC, Skip)` | `RANK() OVER (ORDER BY overall_percentage DESC)` | Percentile Position |
| **College Rank (Dense)** | Dense ranking (1223) where equal scores share rank but consecutive ranks are not skipped. | `STUDENT_RESULTS`<br>`[overall_percentage]` | `RANKX(ALL(Student_Summary), Student_Summary[OverallPercentage], , DESC, Dense)` | `DENSE_RANK() OVER (ORDER BY overall_percentage DESC)` | Distinct Tier Index |

---

## 3. Four-Quadrant Risk Matrix Architecture

```text
                     Overall Percentage & Academics
                        Fail (<40%) / Low (<50%)            Passing (>=50% & 0 Fails)
                    +------------------------------+------------------------------+
 Attendance >= 75%  |        ACADEMIC RISK         |     SAFE / GOOD STANDING     |
 (Exam Eligible)    | Mentoring & remedial coaching| Peer tutors, honors track    |
                    +------------------------------+------------------------------+
 Attendance < 75%   |        CRITICAL RISK         |       ATTENDANCE RISK        |
 (Exam Ineligible)  | Joint parent/counselor review| Attendance condonation alert |
                    +------------------------------+------------------------------+
```

1. **Safe / Good Standing (>= 75% Attendance & >= 50% Marks, 0 Fails):** Eligible for examinations with solid academic trajectory.
2. **Attendance Risk (< 75% Attendance & Passing Academics):** Academically capable, but at immediate risk of debarment due to chronic absenteeism. Automated SMS/email alerts triggered.
3. **Academic Risk (>= 75% Attendance & < 50% Marks or >= 1 Failed Subject):** Attending classes regularly but struggling with course material. Candidates for peer tutoring and supplementary exams.
4. **Critical Risk (< 75% Attendance & Academic Failure):** High severity dual arrear. Requires immediate faculty dean and parental counseling intervention.

---

## 4. Star Schema Architecture

The analytical data warehouse is modeled as a multi-fact **Star Schema**:

```mermaid
erDiagram
    DIM_STUDENT ||--o{ FACT_MARKS : "enrolled in (StudentID)"
    DIM_SUBJECT ||--o{ FACT_MARKS : "assessed in (SubjectCode)"
    DIM_STUDENT ||--o{ FACT_ATTENDANCE : "tracked for (StudentID)"
    DIM_DEPARTMENT ||--o{ DIM_STUDENT : "belongs to (Department)"
    DIM_DATE ||--o{ FACT_ATTENDANCE : "logged during (MonthID)"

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

### Table Roles:
- **`Fact_Marks` (Grain: Student x Subject):** 3,000 transaction rows capturing 6 subjects for 500 students.
- **`Fact_Attendance` (Grain: Student Semester / Monthly):** Captures total class attendance, percentage, and statutory exam clearance.
- **`Dim_Student`:** Conformed demographic master dimension with standardized names, gender, section, and semester.
- **`Dim_Subject`:** Master course catalog detailing credit units and syllabus titles.
- **`Dim_Department`:** Academic organization hierarchy.
- **`Dim_Date`:** Academic calendar dimension tracking instructional months.
