# GradeSight: Power BI & Executive Dashboard Demo Video Narration Script

**Project:** GradeSight — Student Performance & Attendance Dashboard  
**Domain:** HR & Education Analytics | HCL Tech Data Analyst Project  
**Author:** Hardik Dagar  
**Estimated Video Duration:** 3 Minutes 30 Seconds to 4 Minutes  
**Accompanying Video Artifact:** [`docs/demo/dashboard_demo.webm`](file:///c:/Users/Hardik%20Dagar/OneDrive/Documents/3rd%20sem/HCL%20Project/docs/demo/dashboard_demo.webm)  

---

## Script Overview & Speaker Pacing

```text
[0:00 - 0:35]  Part 1: Project Pitch & Problem Statement
[0:35 - 1:20]  Part 2: Executive Overview & KPI Scorecard
[1:20 - 2:05]  Part 3: Risk Quadrant Matrix & Attendance Correlation
[2:05 - 2:50]  Part 4: Department Toppers & Standard Competition Rank Ties
[2:50 - 3:30]  Part 5: Interactive Multi-Level Drill-Down Demonstration
[3:30 - 4:00]  Part 6: Architecture, Business Value & Closing
```

---

## Detailed Narration & Visual Cues

### Part 1: Introduction & Problem Statement (0:00 - 0:35)

**Visual Cue:**  
*Start on the full GradeSight Dashboard header. Slowly zoom in on the title ribbon and global slicers.*

**Spoken Narration:**  
> "Hello everyone. My name is **Hardik Dagar**, and welcome to this demonstration of **GradeSight** — an end-to-end Academic Performance and Attendance Analytics platform developed for the HCL Tech Data Analyst initiative.
>
> In university administration and corporate training divisions, leaders struggle with siloed data. Academic test scores are stored in one database, while biometric class attendance is tracked in another. Crucially, institutions enforce a strict **75% minimum attendance rule** for examination clearance. When these datasets aren't merged early, educators miss the critical window to intervene before students fail or get debarred.
>
> GradeSight bridges this gap through an automated Python ETL pipeline, an Oracle PL/SQL analytical grading engine, and a multi-dimensional Power BI semantic model."

---

### Part 2: Executive Overview & KPI Scorecard (0:35 - 1:20)

**Visual Cue:**  
*Point mouse cursor across the top KPI cards: Total Enrolled (500), Pass Rate (85.4%), Class Avg Score (65.7%), Avg Attendance (74.7%), Exam-Eligible % (51.6%), and At-Risk Count (271). Then pan to the Grade Distribution and Department Comparison charts.*

**Spoken Narration:**  
> "Looking at our **Executive Overview**, the dashboard immediately surfaces high-level institutional health across 500 enrolled engineering students:
>
> - Our **Overall Pass Rate** stands at **85.4%**, with 427 students successfully clearing all 6 enrolled subjects.
> - The **Class Average Score** is **65.7%**, yielding a healthy cumulative GPA of **6.97**.
> - However, looking at the yellow and purple KPI cards reveals an immediate institutional warning: while average attendance is **74.7%**, only **51.6% of students** meet the statutory 75% cutoff. That means **242 students** currently face examination debarment.
> - Down on the left, our **10-Point Grade Scale Distribution** reveals a classic bell curve peaking at Grade B (151 students), with 81 students earning top honours in A and A+.
> - On the department chart, we see that **Civil Engineering** leads with an impressive **92.7% pass rate**, whereas **Electronics and Communication (ECE)** lags at **77.3%**, signaling a clear need for targeted curriculum review."

---

### Part 3: The Four-Quadrant Risk Matrix (1:20 - 2:05)

**Visual Cue:**  
*Click Tab 5: 'Risk Quadrants & Correlation'. Hover over points in each quadrant (Safe green, Attendance Risk blue, Academic Risk yellow, Critical red).*

**Spoken Narration:**  
> "Next, let's look at one of GradeSight's most impactful innovations: the **Four-Quadrant Risk Matrix**.
>
> By correlating Class Attendance against Academic Score — with benchmark reference lines at 75% attendance and 40% passing score — educators can proactively segment students into four actionable tiers:
>
> 1. In green, we have our **Safe Standing cohort** (229 students), possessing strong attendance and passing scores.
> 2. In blue lies the **Attendance Risk group**: **190 students**. These individuals are academically capable — averaging over 70% in marks — but their attendance has slipped between 60% and 74%. Without early warning alerts, these students would be needlessly detained.
> 3. In yellow is **Academic Risk** (29 students), who attend classes regularly but struggle with exams and need tutoring.
> 4. And in red, our **Critical Risk cohort** of 52 students suffering from dual academic and attendance deficits, requiring immediate dean counseling."

---

### Part 4: Academic Merit Leaderboard & Tie Handling (2:05 - 2:50)

**Visual Cue:**  
*Click Tab 3: 'Academic Toppers & Merit (Tie Handling)'. Highlight the yellow Topper cards, specifically showing the tie in Information Technology. Then show the Leaderboard table.*

**Spoken Narration:**  
> "Now let's examine academic merit and ranking.
>
> When compiling honour rolls, equal scores often cause dispute. GradeSight resolves this by utilizing **Standard Competition Ranking (`RANK()`)** alongside **Dense Ranking**.
>
> Notice the top cards: in the **Information Technology Department**, we have an authentic tie for first place! Both **Shaurya Kulkarni** in Section A and **Garima Reddy** in Section B achieved an identical score of **95.00%** and a perfect **10.00 GPA**.
>
> Rather than an arbitrary alphabetical break, our SQL window functions correctly award both students **Rank 1 in IT** and **Rank 2 College-Wide**, skipping Rank 3.
>
> College-wide, **Priya Trivedi** from ECE takes the #1 overall podium with a score of **96.33%**."

---

### Part 5: Interactive Multi-Level Drill-Down (2:50 - 3:30)

**Visual Cue:**  
*Click Tab 2: 'Pass Rate & Department Drill-Down'. Click 'Drill into Sections' on Computer Science, then click 'View Students' on Section A to show the student-level table. Use the breadcrumb to navigate back.*

**Spoken Narration:**  
> "GradeSight is built for hierarchical administrative exploration.
>
> Under the **Drill-Down View**, a Dean starts at the macro level, viewing summary KPIs across all 5 departments.
>
> With one click on **Computer Science**, we drill into its constituent sections: Section A and Section B, comparing their pass rates and GPAs.
>
> Clicking further into **Section A** opens the granular student roster — detailing individual marks, GPAs, risk tags, and letter grades. Our breadcrumb navigation allows instant return to the executive view at any time.
>
> Furthermore, all global slicers across Department, Semester, Section, and Risk Category dynamically filter every visual on the page in sub-second response times."

---

### Part 6: Architecture, Impact & Conclusion (3:30 - 4:00)

**Visual Cue:**  
*Switch back to Tab 1: Executive Overview. Show clean design, consistent palette, and concluding slide or documentation links.*

**Spoken Narration:**  
> "Behind the scenes, GradeSight is powered by:
> - A reproducible **Python ETL pipeline** that handled 144 dirty data anomalies and verified 20 hand-checked students with 100% precision.
> - An enterprise **Oracle PL/SQL procedure package** that automates grade calculations and ranking.
> - And a modular **Star Schema** with robust DAX measures ready for Power BI deployment.
>
> By transforming fragmented data into proactive academic intelligence, GradeSight safeguards student retention and drives educational excellence.
>
> Thank you for watching. My name is **Hardik Dagar**, and all source code, SQL packages, and datasets are open-source on GitHub."

---

## Presentation Delivery Tips
- **Pacing:** Speak clearly, maintaining an enthusiastic and professional tone.
- **Cursor Movement:** Use smooth, deliberate mouse movements. Avoid frantic clicking.
- **Highlighting:** When mentioning specific figures (e.g. 85.4%, 242 students, 190 in attendance risk), pause for 1 second to let the viewer see the corresponding card.
