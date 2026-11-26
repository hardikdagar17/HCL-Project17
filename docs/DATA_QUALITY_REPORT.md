# GradeSight: Data Quality & Cleansing Audit Report

**Project:** GradeSight — Student Performance & Attendance Dashboard  
**Domain:** HR & Education Analytics | HCL Tech Data Analyst Project  
**Author:** Hardik Dagar  
**Audit Date:** November 2026  
**Status:** Completed & Validated  
**Audit Trail Dataset:** [`data/processed/data_quality_log.csv`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/data/processed/data_quality_log.csv)

---

## 1. Executive Summary

Data ingested into educational and corporate performance platforms originates from disparate source systems: student information systems (SIS), biometric attendance logs, and examination grading spreadsheets. Raw data frequently contains duplicates, human input errors, inconsistent text formatting, boundary anomalies, and missing values.

The **GradeSight Data Quality Pipeline** (`python/cleaning.py`) systematically isolates, repairs, and audits all data hygiene defects before ingestion into the Oracle PL/SQL analytical procedures and Power BI semantic models.

During this pipeline run, a total of **144 quality issues** were detected, corrected, and logged with complete before/after audit traceability.

---

## 2. Before vs. After Cleansing Reconciliation Table

| Metric / Anomaly Category | Source Raw Count | Cleaned Processed Count | Net Variance / Issues Repaired | Enforcement Rule Applied |
| :--- | :---: | :---: | :---: | :--- |
| **Total Student Demographic Records** | 508 | 500 | 8 Duplicates Dropped | Exact deduplication by `StudentID` (first occurrence retained). |
| **Total Examination Mark Records** | 3,012 | 3,000 | 12 Duplicates Dropped | Deduplication on composite key `[StudentID, SubjectCode]`. |
| **Total Attendance Records** | 508 | 500 | 8 Duplicates Dropped | Deduplication on `StudentID`. |
| **Absent Exam Marks (`AB` / Blank)** | 15 | 0 | 15 Repaired & Flagged | `TotalMarks` set to 0.0, `IsAbsent=True`, Grade `F` (0.0 GP), counted as Fail. |
| **Missing Demographic Fields (Gender)** | 5 | 0 | 5 Imputed | Imputed via first-name probabilistic dictionary. |
| **Missing / Empty Department** | 2 | 0 | 2 Imputed | Fallback mapped to institutional default ('Computer Science'). |
| **Inconsistent Department Names / Aliases** | 40 | 0 | 40 Standardized | Standardized aliases ('cs', 'it', 'ece', 'mechanical', etc.) to formal title. |
| **Inconsistent Gender / Text Casing** | 35 | 0 | 35 Standardized | Whitespace trimmed and formatted to Title Case. |
| **Attendance Exceeding 100% (> Total Classes)** | 2 | 0 | 2 Clipped | Clipped `ClassesAttended` to `TotalClasses` (100). |
| **Negative Attendance / Scores** | 2 | 0 | 2 Clipped | Clipped to minimum bound (0). |
| **Out-of-range Internal Marks (> 30)** | 1 | 0 | 1 Clipped | Clipped to syllabus maximum (30.0). |
| **Out-of-range Midterm Marks (> 20)** | 1 | 0 | 1 Clipped | Clipped to syllabus maximum (20.0). |
| **Out-of-range EndSem Marks (> 50)** | 1 | 0 | 1 Clipped | Clipped to syllabus maximum (50.0). |
| **Inconsistent / Out-of-Range Total Marks** | 9 | 0 | 9 Recalculated | Recalculated as verified sum: Internal + Midterm + EndSem. |
| **Invalid Attendance Percentages** | 3 | 0 | 3 Recomputed | Recomputed as `round((ClassesAttended / TotalClasses) * 100, 2)`. |

---

## 3. Breakdown by Business Entity

```mermaid
pie title Cleaned Anomalies by Source Entity (Total = 144)
    "Students Demographics (90)" : 90
    "Examination Marks (40)" : 40
    "Attendance Tracking (14)" : 14
```

### 3.1 Students Master (`data/raw/students_raw.csv` -> 90 Fixes)
- **Duplicate Records (8):** Dropped identical student profile rows re-submitted during registration.
- **Department Standardization (40):** Unified abbreviations and irregular text entries (e.g. `' cs '` -> `'Computer Science'`, `'IT'` -> `'Information Technology'`, `'ECE'` -> `'Electronics & Communication'`).
- **Gender Imputation & Casing (25):** 5 missing gender records were resolved using student first names; 20 lowercase/uppercase variations were standardized to Title Case.
- **Name Sanitation (15):** Trailing/leading whitespace removed and transformed into clean Title Case.

### 3.2 Marks Registry (`data/raw/marks_raw.csv` -> 40 Fixes)
- **Duplicate Exam Submissions (12):** Filtered duplicate subject score rows.
- **Absent Mark Policy Enforcement (15):** Examination records with `"AB"`, `"ab"`, or blank marks were assigned score `0.0`, tagged with `IsAbsent = True`, awarded letter grade `F`, and counted as a subject failure.
- **Component Clipping & Consistency (13):**
  - Internal marks capped at 30.0.
  - Midterm marks capped at 20.0.
  - EndSem marks capped at 50.0.
  - Out-of-bound totals (>100 or negative) recomputed from component sums.

### 3.3 Attendance Log (`data/raw/attendance_raw.csv` -> 14 Fixes)
- **Duplicate Records (8):** Removed redundant student attendance entries.
- **Invalid Attendance Corrections (6):**
  - Clipped attended counts exceeding total classes (e.g. 112 attended out of 100 classes clipped to 100).
  - Clipped negative values to 0.
  - Recomputed mathematical percentages: `(ClassesAttended / TotalClasses) * 100`.

---

## 4. Policy Documentation: Absent Marks Rule

> [!IMPORTANT]
> **Academic Integrity Policy for Absenteeism:**  
> When a student is absent from any component of an examination (indicated by `"AB"`, blank, or `"Absent"`), the raw mark is converted to `0.0` and explicitly flagged with `IsAbsent = True`.  
> Per university and institutional evaluation norms, an absent exam does not receive condonation:
> 1. The letter grade assigned is **F (Fail)** with a Grade Point of **0.0**.
> 2. The subject is counted in `SubjectsFailed`.
> 3. Even if the student's mathematical overall percentage across other subjects exceeds 40%, the final `ResultStatus` is automatically marked as **Failed** due to unresolved academic arrears.

---

## 5. Audit Log File Structure

The log file is exported as [`data/processed/data_quality_log.csv`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/data/processed/data_quality_log.csv) and features the following schema:

| Column | Type | Description |
| :--- | :--- | :--- |
| `LogID` | Integer | Auto-incrementing unique audit sequence key. |
| `Entity` | String | Target table (`Students`, `Marks`, `Attendance`). |
| `RecordID` | String | Identifier (`StudentID` or composite `StudentID-SubjectCode`). |
| `Field` | String | Specific attribute cleaned or repaired. |
| `IssueType` | String | Categorization of data defect. |
| `OriginalValue` | String | Dirty raw value before transformation. |
| `CleanedValue` | String | Validated production value after transformation. |
| `ActionTaken` | String | Specific rule or algorithmic step applied. |
| `Timestamp` | Datetime | Execution timestamp. |

---

## 6. Conclusion

With 100% of detected anomalies resolved and logged, the processed data tables (`student_performance_summary.csv`, `student_detailed_scores.csv`, and Power BI Star Schema extracts) conform to enterprise data warehouse standards.
