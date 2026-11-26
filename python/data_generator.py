"""
GradeSight: Student Performance & Attendance Data Generator
Generates realistic raw datasets (500 students, 5 departments, 6 subjects, monthly attendance)
with a fixed random seed (42) and injected data-quality anomalies:
- Absent marks (blank "" or "AB")
- Missing demographic & score values
- Duplicate records across all entities
- Out-of-range marks (negative, >30 internal, >20 midterm, >50 endsem, >100 total)
- Inconsistent text casing and whitespace
- Attendance over 100% and invalid counts
"""

import os
import random
import numpy as np
import pandas as pd

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

NUM_STUDENTS = 500

DEPARTMENTS = [
    'Computer Science',
    'Information Technology',
    'Electronics & Communication',
    'Mechanical Engineering',
    'Civil Engineering'
]

SECTIONS = ['A', 'B']

SUBJECTS = [
    {"code": "CS301", "name": "Database Management Systems", "credits": 4},
    {"code": "CS302", "name": "Data Structures & Algorithms", "credits": 4},
    {"code": "CS303", "name": "Operating Systems", "credits": 3},
    {"code": "CS304", "name": "Software Engineering", "credits": 3},
    {"code": "CS305", "name": "Computer Networks", "credits": 3},
    {"code": "CS306", "name": "Cloud Computing", "credits": 3}
]

MONTHS = ['August', 'September', 'October', 'November']

FIRST_NAMES_MALE = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
    "Shaurya", "Atharva", "Dhruv", "Kabir", "Rudra", "Rohan", "Rahul", "Amit", "Vikram", "Karan",
    "Gaurav", "Deepak", "Manish", "Nikhil", "Akash", "Siddharth", "Harsh", "Kunal", "Mohit", "Tarun",
    "Varun", "Alok", "Pranav", "Dev", "Yash", "Ayush", "Sameer", "Abhishek", "Mayank", "Anurag",
    "Rishabh", "Kartik", "Shivam", "Tushar", "Suraj", "Chirag", "Naveen", "Pankaj", "Hemant", "Rajesh"
]

FIRST_NAMES_FEMALE = [
    "Ananya", "Diya", "Saanvi", "Aadhya", "Pari", "Anika", "Navya", "Angel", "Myra", "Sara",
    "Ira", "Riya", "Aditi", "Meera", "Tanvi", "Pooja", "Priya", "Neha", "Sneha", "Simran",
    "Divya", "Swati", "Kavita", "Preeti", "Bhavna", "Rashmi", "Shreya", "Nidhi", "Pooja", "Aarohi",
    "Khushi", "Kritika", "Vanshika", "Ishita", "Anushka", "Rashi", "Muskan", "Palak", "Sakshi", "Shruti",
    "Saloni", "Payal", "Garima", "Bhumika", "Deepika", "Prachi", "Megha", "Jyoti", "Komal", "Barkha"
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Malhotra", "Bhatia", "Saxena", "Mehta", "Chopra", "Singh", "Kumar",
    "Patel", "Shah", "Reddy", "Nair", "Iyer", "Joshi", "Deshmukh", "Kulkarni", "Mishra", "Pandey",
    "Choudhary", "Agarwal", "Bansal", "Yadav", "Trivedi", "Rathore", "Dubey", "Shukla", "Goyal", "Dagar"
]

def generate_raw_data(num_students=500):
    os.makedirs("data/raw", exist_ok=True)
    
    students = []
    marks_records = []
    attendance_records = []
    attendance_monthly = []
    
    for i in range(1, num_students + 1):
        student_id = f"STU{2024000 + i}"
        
        is_female = random.random() < 0.48
        if is_female:
            fname = random.choice(FIRST_NAMES_FEMALE)
            gender = "Female"
        else:
            fname = random.choice(FIRST_NAMES_MALE)
            gender = "Male"
            
        lname = random.choice(LAST_NAMES)
        full_name = f"{fname} {lname}"
        dept = random.choice(DEPARTMENTS)
        section = random.choice(SECTIONS)
        
        # Base ability for realistic correlation
        ability = float(np.clip(np.random.normal(loc=68, scale=14), 28, 97))
        # Base attendance factor
        att_base = float(np.clip(ability * 0.35 + np.random.normal(loc=52, scale=12), 35, 99))
        
        # Monthly classes (4 months, 25 classes each = 100 classes total)
        total_monthly_classes = 25
        monthly_attended_list = []
        
        for m in MONTHS:
            m_att_pct = float(np.clip(att_base + np.random.normal(0, 4), 20, 100))
            m_attended = int(round((m_att_pct / 100.0) * total_monthly_classes))
            m_attended = max(0, min(total_monthly_classes, m_attended))
            monthly_attended_list.append(m_attended)
            
            attendance_monthly.append({
                "StudentID": student_id,
                "Month": m,
                "TotalClasses": total_monthly_classes,
                "ClassesAttended": m_attended,
                "AttendancePercentage": round((m_attended / total_monthly_classes) * 100, 2)
            })
            
        overall_total_classes = sum([total_monthly_classes for _ in MONTHS])
        overall_attended = sum(monthly_attended_list)
        overall_att_pct = round((overall_attended / overall_total_classes) * 100, 2)
        
        attendance_records.append({
            "StudentID": student_id,
            "TotalClasses": overall_total_classes,
            "ClassesAttended": overall_attended,
            "AttendancePercentage": overall_att_pct
        })
        
        # Subject Marks
        for sub in SUBJECTS:
            score_factor = ability / 100.0
            
            internal = int(np.clip(np.random.normal(loc=score_factor * 30, scale=3.2), 6, 30))
            midterm = int(np.clip(np.random.normal(loc=score_factor * 20, scale=2.8), 4, 20))
            endsem = int(np.clip(np.random.normal(loc=score_factor * 50, scale=6.5), 10, 50))
            total = internal + midterm + endsem
            
            marks_records.append({
                "StudentID": student_id,
                "SubjectCode": sub["code"],
                "SubjectName": sub["name"],
                "Credits": sub["credits"],
                "InternalMarks": internal,
                "MidtermMarks": midterm,
                "EndSemMarks": endsem,
                "TotalMarks": total
            })
            
        students.append({
            "StudentID": student_id,
            "StudentName": full_name,
            "Gender": gender,
            "Department": dept,
            "Section": section,
            "Semester": "Semester 3"
        })

    df_students = pd.DataFrame(students)
    df_marks = pd.DataFrame(marks_records)
    df_attendance = pd.DataFrame(attendance_records)
    df_attendance_monthly = pd.DataFrame(attendance_monthly)
    
    # Cast mark columns to object to allow injecting raw anomalies (e.g. "AB", "", nulls)
    for col in ['InternalMarks', 'MidtermMarks', 'EndSemMarks', 'TotalMarks']:
        df_marks[col] = df_marks[col].astype(object)
    for col in ['ClassesAttended', 'AttendancePercentage']:
        df_attendance[col] = df_attendance[col].astype(object)
    for col in ['Department', 'Gender', 'StudentName']:
        df_students[col] = df_students[col].astype(object)
    
    # -------------------------------------------------------------
    # Explicit Benchmark Profiles for the Hand-Check & Edge Cases
    # STU2024001 to STU2024020 will have deterministic benchmark values
    # -------------------------------------------------------------
    deterministic_cases = {
        # 1. Outstanding Topper - 90% boundary exactly
        1: {"att": (100, 95, 95.0), "marks": [90, 90, 90, 90, 90, 90], "notes": "Boundary 90% A+"},
        # 2. Excellent - 80% boundary exactly
        2: {"att": (100, 88, 88.0), "marks": [80, 80, 80, 80, 80, 80], "notes": "Boundary 80% A"},
        # 3. Very Good - 70% boundary exactly
        3: {"att": (100, 82, 82.0), "marks": [70, 70, 70, 70, 70, 70], "notes": "Boundary 70% B+"},
        # 4. Good - 60% boundary exactly
        4: {"att": (100, 78, 78.0), "marks": [60, 60, 60, 60, 60, 60], "notes": "Boundary 60% B"},
        # 5. Average - 50% boundary exactly
        5: {"att": (100, 76, 76.0), "marks": [50, 50, 50, 50, 50, 50], "notes": "Boundary 50% C"},
        # 6. Pass - 40% boundary exactly across all subjects
        6: {"att": (100, 80, 80.0), "marks": [40, 40, 40, 40, 40, 40], "notes": "Boundary 40% D"},
        # 7. Boundary 39 in one subject (Fail threshold)
        7: {"att": (100, 85, 85.0), "marks": [39, 65, 70, 68, 72, 75], "notes": "Single subject fail at 39"},
        # 8. Tie Student A (Total 480/600 = 80.0%, CGPA 9.0)
        8: {"att": (100, 88, 88.0), "marks": [82, 78, 80, 80, 80, 80], "notes": "Tie Candidate A"},
        # 9. Tie Student B (Total 480/600 = 80.0%, CGPA 9.0)
        9: {"att": (100, 84, 84.0), "marks": [80, 80, 82, 78, 80, 80], "notes": "Tie Candidate B"},
        # 10. Low Attendance (<75%) with Passing Grades (Attendance Risk)
        10: {"att": (100, 62, 62.0), "marks": [75, 72, 78, 70, 74, 76], "notes": "Attendance Risk (62% att)"},
        # 11. Absent EndSem mark in CS301 -> Absent / Fail
        11: {"att": (100, 80, 80.0), "marks": ["AB_ENDSEM", 65, 60, 62, 58, 64], "notes": "Absent EndSem in CS301"},
        # 12. Critical Risk (Low Attendance 55% AND Fail/Low Academics)
        12: {"att": (100, 55, 55.0), "marks": [35, 38, 42, 45, 36, 40], "notes": "Critical Risk (<75% att & failed)"},
        # 13. Safe / Good Standing High Achiever
        13: {"att": (100, 94, 94.0), "marks": [85, 88, 92, 86, 89, 90], "notes": "Safe High Achiever"},
        # 14. Academic Risk with Normal Attendance (overall < 50% or failed subject)
        14: {"att": (100, 86, 86.0), "marks": [38, 42, 40, 44, 42, 45], "notes": "Academic Risk (failed 1 sub)"},
        # 15. Near-boundary 79.9% overall (Must be B+, not A)
        # CS301:4, CS302:4, CS303:3, CS304:3, CS305:3, CS306:3. Total credits=20.
        # Marks: [80, 80, 80, 80, 80, 79] -> Total=479/600 = 79.83% -> Grade B+
        15: {"att": (100, 82, 82.0), "marks": [80, 80, 80, 80, 80, 79], "notes": "Near-boundary 79.83% B+"},
        # 16. Supreme Department Topper (95.0%)
        16: {"att": (100, 98, 98.0), "marks": [95, 96, 94, 95, 96, 94], "notes": "Overall Class Topper"},
        # 17. Near-boundary 89.83% overall (Must be A, not A+)
        17: {"att": (100, 90, 90.0), "marks": [90, 90, 90, 90, 90, 89], "notes": "Near-boundary 89.83% A"},
        # 18. Attendance Threshold exact 75.0% (Eligible)
        18: {"att": (100, 75, 75.0), "marks": [65, 68, 70, 66, 68, 72], "notes": "Exact 75.0% Attendance (Eligible)"},
        # 19. Attendance Threshold exact 74.0% (<75% Ineligible)
        19: {"att": (100, 74, 74.0), "marks": [65, 68, 70, 66, 68, 72], "notes": "74.0% Attendance (Ineligible)"},
        # 20. Multiple Failed Subjects (3 failures)
        20: {"att": (100, 80, 80.0), "marks": [32, 35, 38, 55, 60, 58], "notes": "Multiple Fails (3 subjects)"}
    }
    
    # Overwrite deterministic profiles
    for s_idx, d_info in deterministic_cases.items():
        stu_id = f"STU{2024000 + s_idx}"
        
        # Attendance
        tot, att, pct = d_info["att"]
        df_attendance.loc[df_attendance['StudentID'] == stu_id, 'TotalClasses'] = tot
        df_attendance.loc[df_attendance['StudentID'] == stu_id, 'ClassesAttended'] = att
        df_attendance.loc[df_attendance['StudentID'] == stu_id, 'AttendancePercentage'] = pct
        
        # Monthly attendance update
        base_m_att = att // 4
        rem = att % 4
        m_counts = [base_m_att + (1 if k < rem else 0) for k in range(4)]
        for m_i, m_val in enumerate(MONTHS):
            m_pct = round((m_counts[m_i] / 25.0) * 100, 2)
            df_attendance_monthly.loc[(df_attendance_monthly['StudentID'] == stu_id) & (df_attendance_monthly['Month'] == m_val), 'ClassesAttended'] = m_counts[m_i]
            df_attendance_monthly.loc[(df_attendance_monthly['StudentID'] == stu_id) & (df_attendance_monthly['Month'] == m_val), 'AttendancePercentage'] = m_pct
            
        # Marks
        marks_list = d_info["marks"]
        for sub_idx, sub in enumerate(SUBJECTS):
            target_mark = marks_list[sub_idx]
            mask = (df_marks['StudentID'] == stu_id) & (df_marks['SubjectCode'] == sub["code"])
            
            if target_mark == "AB_ENDSEM":
                df_marks.loc[mask, 'InternalMarks'] = 22
                df_marks.loc[mask, 'MidtermMarks'] = 14
                df_marks.loc[mask, 'EndSemMarks'] = "AB"
                df_marks.loc[mask, 'TotalMarks'] = "AB"
            else:
                score = int(target_mark)
                # Split score into internal, midterm, endsem
                internal = min(30, int(score * 0.30))
                midterm = min(20, int(score * 0.20))
                endsem = score - (internal + midterm)
                df_marks.loc[mask, 'InternalMarks'] = internal
                df_marks.loc[mask, 'MidtermMarks'] = midterm
                df_marks.loc[mask, 'EndSemMarks'] = endsem
                df_marks.loc[mask, 'TotalMarks'] = score

    # -------------------------------------------------------------
    # Inject Realistic Dirt & Anomalies into the General Population (STU2024021 - STU2024500)
    # -------------------------------------------------------------
    
    # 1. Inconsistent text casing & whitespace in Students
    casing_variants = [
        "computer science", "COMPUTER SCIENCE", "  Computer Science  ", "  cs  ",
        "information technology", "INFORMATION TECHNOLOGY", " IT ",
        "electronics & communication", "ECE", " Electronics & Communication ",
        "mechanical engineering", "MECHANICAL", "  Mechanical Engineering  ",
        "civil engineering", "CIVIL", " Civil Engineering "
    ]
    for idx in range(25, 65):
        df_students.loc[idx, 'Department'] = random.choice(casing_variants)
    for idx in range(30, 50):
        df_students.loc[idx, 'Gender'] = random.choice(["male", "MALE", " female ", "FEMALE", "feMale"])
    for idx in range(40, 55):
        df_students.loc[idx, 'StudentName'] = "  " + df_students.loc[idx, 'StudentName'].lower() + "  "

    # 2. Missing demographic values
    for idx in [70, 71, 72, 73, 74]:
        df_students.loc[idx, 'Gender'] = np.nan
    for idx in [80, 81]:
        df_students.loc[idx, 'Department'] = ""

    # 3. Absent marks (blank "" or "AB") in marks
    # Subject absent injections
    target_marks_indices = list(range(200, 240, 3))
    for i, m_idx in enumerate(target_marks_indices):
        if m_idx < len(df_marks):
            val = "AB" if i % 2 == 0 else ""
            df_marks.loc[m_idx, 'EndSemMarks'] = val
            df_marks.loc[m_idx, 'TotalMarks'] = val
    for m_idx in [250, 260, 270]:
        df_marks.loc[m_idx, 'InternalMarks'] = ""
    for m_idx in [280, 290]:
        df_marks.loc[m_idx, 'TotalMarks'] = np.nan

    # 4. Out-of-range marks
    # Negative marks
    df_marks.loc[310, 'InternalMarks'] = -5
    df_marks.loc[311, 'TotalMarks'] = -10
    # Marks > 30 internal, > 20 midterm, > 50 endsem, > 100 total
    df_marks.loc[320, 'InternalMarks'] = 38
    df_marks.loc[321, 'MidtermMarks'] = 26
    df_marks.loc[322, 'EndSemMarks'] = 62
    df_marks.loc[323, 'TotalMarks'] = 118

    # 5. Attendance above 100% and invalid counts
    df_attendance.loc[90, 'ClassesAttended'] = 112
    df_attendance.loc[90, 'AttendancePercentage'] = 112.0
    df_attendance.loc[91, 'ClassesAttended'] = 105
    df_attendance.loc[91, 'AttendancePercentage'] = 105.0
    df_attendance.loc[92, 'ClassesAttended'] = -4
    df_attendance.loc[92, 'AttendancePercentage'] = -4.0

    # 6. Duplicate rows injection
    # Duplicate 8 students
    dup_students = df_students.iloc[100:108].copy()
    df_students = pd.concat([df_students, dup_students], ignore_index=True)
    
    # Duplicate 12 marks
    dup_marks = df_marks.iloc[500:512].copy()
    df_marks = pd.concat([df_marks, dup_marks], ignore_index=True)
    
    # Duplicate 8 attendance rows
    dup_att = df_attendance.iloc[120:128].copy()
    df_attendance = pd.concat([df_attendance, dup_att], ignore_index=True)

    # Save to data/raw/
    df_students.to_csv("data/raw/students_raw.csv", index=False)
    df_marks.to_csv("data/raw/marks_raw.csv", index=False)
    df_attendance.to_csv("data/raw/attendance_raw.csv", index=False)
    df_attendance_monthly.to_csv("data/raw/attendance_monthly_raw.csv", index=False)
    
    print(f"Generated raw synthetic dataset with realistic dirt (Seed={RANDOM_SEED}):")
    print(f"  - Students: {len(df_students)} rows (500 unique + duplicates)")
    print(f"  - Marks: {len(df_marks)} rows (3000 base + duplicates, AB, nulls, out-of-range)")
    print(f"  - Attendance: {len(df_attendance)} rows (500 base + duplicates, >100%)")
    print(f"  - Monthly Attendance: {len(df_attendance_monthly)} rows (2000 monthly records)")
    
    return df_students, df_marks, df_attendance, df_attendance_monthly

if __name__ == "__main__":
    generate_raw_data(num_students=NUM_STUDENTS)
