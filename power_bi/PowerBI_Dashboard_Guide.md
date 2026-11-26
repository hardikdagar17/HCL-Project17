# Power BI Class Results & Student Performance Dashboard Setup Guide

**Project:** GradeSight — Student Performance & Attendance Analytics  
**Domain:** HR & Education Analytics | HCL Tech Data Analyst Project  
**Author:** Hardik Dagar  
**Target File:** `GradeSight_Dashboard.pbix`  

> [!IMPORTANT]
> This guide provides the complete, exact click-by-click instructions to build the multi-page interactive Power BI Desktop dashboard (`.pbix`) from scratch using the exported Star Schema datasets in [`power_bi/data/`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/power_bi/data/).

---

## 1. Quick Data Ingestion (Power Query)

1. Launch **Power BI Desktop**.
2. Click **Get Data** &rarr; **Text/CSV**.
3. Navigate to `power_bi/data/` and import the following tables:
   - `Dim_Student.csv`
   - `Dim_Subject.csv`
   - `Dim_Department.csv`
   - `Dim_Date.csv`
   - `Fact_Marks.csv`
   - `Fact_Attendance.csv`
   - `student_performance_summary.csv` (Name table: `Student_Summary`)
   - `student_detailed_scores.csv` (Name table: `Detailed_Marks`)
4. In **Power Query Editor**, verify data types:
   - **`Student_Summary`:**
     - `StudentID`, `StudentName`, `Department`, `Section`, `Semester`, `OverallGrade`, `ResultStatus`, `RiskCategory`: **Text**
     - `OverallTotalMarks`, `OverallPercentage`, `GPA`, `AttendancePercentage`: **Decimal Number**
     - `Rank`, `DenseRank`, `DeptRank`: **Whole Number**
     - `IsExamEligible`: **True/False**
   - **`Fact_Marks`:**
     - `InternalMarks`, `MidtermMarks`, `EndSemMarks`, `TotalMarks`, `GradePoint`: **Decimal Number**
     - `Credits`, `MarkFactID`: **Whole Number**
     - `IsSubjectPass`, `IsAbsent`: **True/False**
5. Click **Close & Apply**.

---

## 2. Star Schema Model View Configuration

Navigate to **Model View** (left navigation bar icon):

```mermaid
erDiagram
    DIM_STUDENT ||--o{ FACT_MARKS : "StudentID (1 to Many)"
    DIM_SUBJECT ||--o{ FACT_MARKS : "SubjectCode (1 to Many)"
    DIM_STUDENT ||--o{ FACT_ATTENDANCE : "StudentID (1 to Many)"
    DIM_STUDENT ||--o{ STUDENT_SUMMARY : "StudentID (1 to 1)"
    STUDENT_SUMMARY ||--o{ DETAILED_MARKS : "StudentID (1 to Many)"
```

### Establish Relationships:
1. Drag `Dim_Student[StudentID]` to `Fact_Marks[StudentID]` &rarr; **1:* (One-to-Many)**, Cross-filter: **Single**.
2. Drag `Dim_Subject[SubjectCode]` to `Fact_Marks[SubjectCode]` &rarr; **1:* (One-to-Many)**, Cross-filter: **Single**.
3. Drag `Dim_Student[StudentID]` to `Fact_Attendance[StudentID]` &rarr; **1:* (One-to-Many)**, Cross-filter: **Single**.
4. Drag `Student_Summary[StudentID]` to `Detailed_Marks[StudentID]` &rarr; **1:* (One-to-Many)**, Cross-filter: **Both**.

---

## 3. Enter DAX Measures Table

1. In the **Home** tab, click **Enter Data**. Name the table `_Measures` and click **Load**.
2. Right-click `_Measures` &rarr; click **New Measure**.
3. Copy and paste each DAX measure from [`power_bi/dax_measures.dax`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/power_bi/dax_measures.dax):
   - `Total Students = COUNTROWS('Student_Summary')`
   - `Overall Pass Rate = DIVIDE(CALCULATE(COUNTROWS('Student_Summary'), 'Student_Summary'[ResultStatus] = "Passed"), [Total Students], 0)`
   - `Average Class Score = AVERAGE('Student_Summary'[OverallPercentage])`
   - `Average Class GPA = AVERAGE('Student_Summary'[GPA])`
   - `Average Attendance Rate = AVERAGE('Student_Summary'[AttendancePercentage])`
   - `Exam Eligible Students = CALCULATE(COUNTROWS('Student_Summary'), 'Student_Summary'[AttendancePercentage] >= 75)`
   - `Attendance Compliance % = DIVIDE([Exam Eligible Students], [Total Students], 0)`
   - `Standard College Rank = RANKX(ALL('Student_Summary'), CALCULATE(MAX('Student_Summary'[OverallPercentage])), , DESC, Skip)`
   - `Dense College Rank = RANKX(ALL('Student_Summary'), CALCULATE(MAX('Student_Summary'[OverallPercentage])), , DESC, Dense)`
   - `Department Rank = RANKX(ALLEXCEPT('Student_Summary', 'Student_Summary'[Department]), CALCULATE(MAX('Student_Summary'[OverallPercentage])), , DESC, Skip)`
4. Set measure formats:
   - `Overall Pass Rate`, `Average Class Score`, `Average Attendance Rate`, `Attendance Compliance %`: **Percentage (`0.0%`)**
   - `Average Class GPA`: **Decimal (`0.00`)**
   - `Total Students`, `Exam Eligible Students`: **Whole Number (`#,##0`)**

---

## 4. Multi-Page Dashboard Construction

### Page 1: Executive Class Results & Performance Overview
*Target Audience: Deans, Department Chairs, Academic Directors*

1. **Header & Global Slicers (Top Ribbon):**
   - Add a Title Text Box: **GradeSight: Executive Academic Performance & Attendance Dashboard**.
   - Slicer 1: `Student_Summary[Department]` (Horizontal or Dropdown).
   - Slicer 2: `Student_Summary[Section]` (Tile style: `A`, `B`).
   - Slicer 3: `Student_Summary[RiskCategory]` (Dropdown).
2. **KPI Callout Cards Ribbon (5 Cards across top):**
   - Card 1: `[Total Students]` | Label: **Enrolled Students**
   - Card 2: `[Overall Pass Rate]` | Label: **Overall Pass Rate** (Conditional background fill: `#10b981` if >= 85%)
   - Card 3: `[Average Class Score]` | Label: **Class Avg Score**
   - Card 4: `[Average Class GPA]` | Label: **Class Avg GPA**
   - Card 5: `[Attendance Compliance %]` | Label: **Exam-Eligible % (>=75%)**
3. **Visual 1: Grade Distribution (Clustered Column Chart):**
   - X-Axis: `Student_Summary[OverallGrade]` (Sort by grade point order: A+, A, B+, B, C, D, F).
   - Y-Axis: `[Total Students]`.
   - Data Colors: Soft navy `#3b82f6` with `#ef4444` for F.
4. **Visual 2: Risk Matrix Breakdown (Donut Chart):**
   - Legend: `Student_Summary[RiskCategory]`.
   - Values: `[Total Students]`.
   - Colors:
     - Safe: `#10b981` (Green)
     - Attendance Risk: `#3b82f6` (Blue)
     - Academic Risk: `#f59e0b` (Amber)
     - Critical Risk: `#ef4444` (Red)
5. **Visual 3: Department Pass Rate Comparison (Clustered Bar Chart):**
   - Y-Axis: `Student_Summary[Department]`.
   - X-Axis: `[Overall Pass Rate]`, `[Average Class Score]`.

---

### Page 2: Risk Matrix & Attendance vs Academic Correlation
*Target Audience: Student Mentors, Counselors, Faculty Advisors*

1. **Scatter Plot (Power BI Risk Quadrant Chart):**
   - **X-Axis:** `Student_Summary[AttendancePercentage]`.
   - **Y-Axis:** `Student_Summary[OverallPercentage]`.
   - **Legend:** `Student_Summary[RiskCategory]`.
   - **Tooltips:** `StudentName`, `StudentID`, `GPA`, `ResultStatus`.
   - **Constant Reference Lines (Analytics Pane):**
     - Add X-Axis Constant Line at `75.0%` (Attendance Cutoff, Dashed, `#ef4444`).
     - Add Y-Axis Constant Line at `40.0%` (Pass Mark Cutoff, Dashed, `#f59e0b`).
2. **Low Attendance Action Table (<75% Threshold):**
   - Visual: **Table**.
   - Columns: `StudentID`, `StudentName`, `Department`, `Section`, `AttendancePercentage`, `OverallPercentage`, `GPA`, `ResultStatus`, `RiskCategory`.
   - Filter on Visual: `AttendancePercentage < 75.0`.
   - Sort: `AttendancePercentage` **Ascending** (worst deficits on top).

---

### Page 3: Academic Merit, Toppers & Department Drill-Through
*Target Audience: Examination Cell, Merit Evaluation Committee*

1. **Department Toppers View (Cards / Multi-Row Card):**
   - Visual: **Matrix** or **Table**.
   - Rows: `Student_Summary[Department]`.
   - Columns: `Student_Summary[StudentName]`, `Student_Summary[OverallPercentage]`, `Student_Summary[GPA]`.
   - Visual Filter: `[Department Rank] = 1`.
   - *Note:* If multiple students in a department tie for 1st place, both are displayed automatically.
2. **College-wide Merit Leaderboard:**
   - Visual: **Table**.
   - Columns: `[Standard College Rank]`, `[Dense College Rank]`, `StudentID`, `StudentName`, `Department`, `Section`, `OverallPercentage`, `GPA`, `OverallGrade`.
   - Visual Filter: Top `25` by `[Standard College Rank]`.
3. **Drill-Through Setup (Department to Student):**
   - In Page 3 settings, drag `Student_Summary[Department]` into the **Drill-through** field bucket.
   - Right-clicking any department bar on Page 1 now enables **Drill-through &rarr; Page 3** to filter the entire view to that department's class sections and students.

---

## 5. Bookmarks & Interactive Navigation

1. **Add View Bookmarks:**
   - View &rarr; **Bookmarks** &rarr; Add:
     - `Bkm_All_Departments`
     - `Bkm_Critical_Risks_Only` (Filter `RiskCategory = 'Critical Risk (Acad + Att)'`)
     - `Bkm_Low_Attendance_Only` (Filter `AttendancePercentage < 75`)
2. **Navigation Buttons:**
   - Add buttons with Page Navigation actions to allow users to switch seamlessly between Page 1 (Overview), Page 2 (Risk Scatter), and Page 3 (Toppers).
