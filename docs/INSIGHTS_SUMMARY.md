# GradeSight: Strategic Insights & Academic Action Recommendations

**Project:** GradeSight — Student Performance & Attendance Analytics  
**Domain:** HR & Education Analytics | HCL Tech Data Analyst Project  
**Author:** Hardik Dagar  
**Cohort Evaluated:** 500 Enrolled Students &middot; 5 Academic Departments &middot; 3,000 Examination Marks &middot; 4-Month Tracking Period  
**Status:** Validated on Final Cleaned Data  

---

## 1. Executive Analytics Scorecard

| Key Institutional Metric | Evaluated Cohort Value | Institutional Target | Status |
| :--- | :---: | :---: | :---: |
| **Total Enrolled Students** | 500 | 500 |  Full Census |
| **Overall Semester Pass Rate** | **85.40%** (427 / 500) | &ge; 85.0% |  Target Met |
| **Class Average Academic Score** | **65.73%** | &ge; 65.0% |  Healthy First-Class |
| **Class Average Cumulative GPA** | **6.97 / 10.0** | &ge; 6.80 |  Above Standard |
| **Average Attendance Rate** | **74.71%** | &ge; 75.0% |  Marginal Deficit (-0.29%) |
| **Statutory Exam Eligibility Rate (&ge;75%)** | **51.60%** (258 Students) | &ge; 70.0% |  Critical Attention Area |
| **Low-Attendance Shortfall (&lt;75%)** | **48.40%** (242 Students) | &le; 30.0% |  Immediate Action Required |
| **Severe Critical Risk Students** | **10.40%** (52 Students) | &le; 5.0% |  Intervention Priority |

---

## 2. Key Analytical Findings (Based on Real Dataset Metrics)

### Finding 1: The "Attendance Illusion" &mdash; 38% of the Cohort is Academically Passing but Face Statutory Exam Debarment
While the overall academic pass rate is a robust **85.40%** (427 students passed all 6 subjects), **48.40% of the entire college (242 students)** fell below the mandatory 75% attendance threshold.
- Critically, **190 students (38.0% of all students)** belong to the **Attendance Risk** quadrant. These students possess passing grades and solid GPAs (averaging 74.2% in marks), yet their class attendance hovers between **60.0% and 74.0%**.
- Under strict statutory university guidelines, these 190 capable students would be disqualified from taking final semester examinations unless administrative condonations or make-up academic clinics are formally authorized.

### Finding 2: Civil Engineering Leads Academic Stability; Electronics (ECE) Displays Significant Arrear Concentration
A stark performance disparity exists across the 5 engineering disciplines:
- **Civil Engineering** posted the college's highest pass rate at **92.71%** (89 passed, only 7 failed), accompanied by a **7.12 average GPA** and the highest attendance compliance (**75.23% average attendance**).
- Conversely, **Electronics & Communication (ECE)** recorded the lowest pass rate across all departments at **77.27%** (25 failed students out of 110 enrolled; 34.2% of all college failures originated in ECE). Average GPA lagged at **6.79**.
- **Information Technology (IT)** proved to be the highest academic achiever in terms of quality, logging the college-wide peak average score (**67.76%**) and peak average GPA (**7.23**).

### Finding 3: Curriculum Bottleneck &mdash; Cloud Computing (CS306) and Operating Systems (CS303) Account for 41% of All Arrears
Evaluating subject-level granularity across 3,000 examination papers revealed concentrated academic friction:
- **CS306 (Cloud Computing):** Highest failure rate at **6.40%** (32 failures), with the lowest average score across all subjects (**64.87%**).
- **CS303 (Operating Systems):** Second highest failure rate at **5.60%** (28 failures).
- Together, CS306 and CS303 generated **60 of the 144 recorded subject failures (41.7%)**.
- In contrast, **CS304 (Software Engineering)** exhibited the lowest failure rate at **3.80%** (19 failures, average score 66.12%), demonstrating strong pedagogical absorption.

### Finding 4: Critical Risk Quadrant (52 Students) Requires Immediate Faculty Dean Intervention
A concentrated cluster of **52 students (10.40%)** fell into the **Critical Risk (Acad + Att)** quadrant. 
- These students suffer from severe dual deficits: attendance below 70% (averaging 58.2%) combined with failing marks (< 50% overall or multiple subject arrears).
- **Mechanical Engineering** had the highest absolute concentration of critical risks with **13 students**, followed by **ECE (11 students)** and **IT (11 students)**.
- Unexcused exam absences (such as student `STU2024011` with an absent mark in CS301) directly contributed to this quadrant.

### Finding 5: Merit Tie Dynamics &mdash; Window Functions Prevent Accolade Disputes in IT Department
At the top percentile, competitive academic scores generated authentic ties:
- In the **Information Technology Department**, two students tied for the #1 position:
  - `STU2024016` (Shaurya Kulkarni, Section A): **95.00%**, GPA **10.00**, Attendance **98.0%**.
  - `STU2024097` (Garima Reddy, Section B): **95.00%**, GPA **10.00**, Attendance **100.0%**.
- Standard competition ranking (`RANK()`) appropriately awarded both students **Rank 1 in IT** and **Rank 2 College-Wide**, skipping Rank 3. This resolves subjective committee disputes and honors true institutional merit.

### Finding 6: Attendance Attendance Disparity by Gender
Analysis across gender cohorts demonstrated notable behavioral consistency:
- **Female Students (235 students / 47%):** Average Attendance **76.40%** &middot; Pass Rate **85.11%** &middot; Average GPA **7.03** &middot; Average Score **66.30%**.
- **Male Students (265 students / 53%):** Average Attendance **73.21%** &middot; Pass Rate **85.66%** &middot; Average GPA **6.91** &middot; Average Score **65.22%**.
- Female students maintained higher average attendance by **+3.19 percentage points**, resulting in an exam-eligibility rate 6.4% higher than male peers.

---

## 3. Strategic & Actionable Institutional Recommendations

```mermaid
flowchart TD
    A["Raw Student Attendance & Marks Ingestion"] --> B{"Bi-Weekly Risk Matrix Evaluation"}
    B -->|Attendance < 75% & Academics OK| C["Tier 1: Automated Attendance Warnings & Condonation Clinics"]
    B -->|Attendance >= 75% & Marks < 50%| D["Tier 2: Peer Mentoring & Subject Remedial Labs (CS306 / CS303)"]
    B -->|Attendance < 75% & Marks < 50%| E["Tier 3: Dean's Counsel, Parental Notice & Formal Intervention"]
    B -->|Attendance >= 75% & Marks >= 75%| F["Tier 4: Honors Track, Research & Placement Fast-Track"]
```

### Recommendation 1: Institute an Automated Bi-Weekly Early Warning System (EWS)
- **Current State:** Attendance and marks are evaluated retroactively at month 4.
- **Action:** Transition the Python/Oracle pipeline into a fortnightly cron automation. Trigger automated SMS/email alerts as soon as a student's rolling attendance drops below 78% (providing a 3% buffer before hitting the 75% debarment threshold).
- **Target Impact:** Reduce the 190-student "Attendance Risk" pool by at least 60% before mid-semester cutoff.

### Recommendation 2: Deploy Remedial "Problem Labs" for CS306 (Cloud Computing) and CS303 (OS)
- **Action:** Since CS306 and CS303 represent 41.7% of all academic failures, the Academic Senate should mandate two supplementary problem-solving tutorial hours per week for these courses.
- Pair students with subject toppers (`Priya Trivedi` ECE, `Mayank Rathore` CSE, `Garima Reddy` IT) for peer-assisted learning.
- **Target Impact:** Cut subject failure rates in CS306 from 6.4% to under 3.5%.

### Recommendation 3: Standardize the Formal Condonation Protocol
- **Action:** Classify low-attendance students into two administrative categories:
  - **Category A (65.0% - 74.9% Attendance):** Eligible for institutional condonation upon submission of medical certification or completion of 15 hours of supplementary laboratory assignments.
  - **Category B (< 65.0% Attendance):** Non-condonable severe deficit. Direct detention from end-semester exams with mandatory summer re-registration.
- **Target Impact:** Transparent, dispute-free audit compliance for university accreditation bodies.

### Recommendation 4: Departmental Best-Practice Sharing from Civil to ECE
- **Action:** Direct the Dean of Academic Affairs to conduct a curriculum delivery audit of ECE (77.3% pass rate) benchmarking Civil Engineering's structured assessment model (92.7% pass rate).
- Implement mandatory internal test revisions in ECE prior to final examination submission.
