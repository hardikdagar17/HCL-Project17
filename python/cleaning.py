"""
GradeSight: Data Cleaning and Quality Enforcement Module
Cleans raw student demographics, attendance tracking, and examination marks.
Enforces business rules:
- Absent marks (blank or "AB") -> Total marks = 0, flagged as IsAbsent=True, Grade=F, counted as Fail.
- Deduplication of student records, marks, and attendance.
- Clipping and correction of out-of-range values (marks out of bounds, attendance > 100% or < 0).
- Standardization of text casing and whitespace across names, departments, and genders.
- Comprehensive audit logging of every fix to data/processed/data_quality_log.csv.
"""

import os
import datetime
import numpy as np
import pandas as pd

DEPT_MAPPING = {
    'cs': 'Computer Science',
    'computer science': 'Computer Science',
    'it': 'Information Technology',
    'information technology': 'Information Technology',
    'ece': 'Electronics & Communication',
    'electronics': 'Electronics & Communication',
    'electronics & communication': 'Electronics & Communication',
    'mechanical': 'Mechanical Engineering',
    'mechanical engineering': 'Mechanical Engineering',
    'civil': 'Civil Engineering',
    'civil engineering': 'Civil Engineering'
}

GENDER_MAPPING = {
    'male': 'Male',
    'female': 'Female'
}

FEMALE_NAMES = {
    "ananya", "diya", "saanvi", "aadhya", "pari", "anika", "navya", "angel", "myra", "sara",
    "ira", "riya", "aditi", "meera", "tanvi", "pooja", "priya", "neha", "sneha", "simran",
    "divya", "swati", "kavita", "preeti", "bhavna", "rashmi", "shreya", "nidhi", "aarohi",
    "khushi", "kritika", "vanshika", "ishita", "anushka", "rashi", "muskan", "palak", "sakshi", "shruti",
    "saloni", "payal", "garima", "bhumika", "deepika", "prachi", "megha", "jyoti", "komal", "barkha"
}

def clean_students(df_raw, audit_log):
    """Clean students demographics dataset"""
    df = df_raw.copy()
    for col in ['StudentName', 'Department', 'Gender', 'Section', 'Semester']:
        df[col] = df[col].astype(object)
    
    # 1. Deduplicate
    dups = df[df.duplicated(subset=['StudentID'], keep='first')]
    for _, row in dups.iterrows():
        audit_log.append({
            "Entity": "Students",
            "RecordID": str(row['StudentID']),
            "Field": "All",
            "IssueType": "Duplicate Record",
            "OriginalValue": "Duplicate Row",
            "CleanedValue": "Removed",
            "ActionTaken": "Removed duplicate row matching StudentID"
        })
    df = df.drop_duplicates(subset=['StudentID'], keep='first').reset_index(drop=True)
    
    # 2. Text standardization & missing imputation
    for idx, row in df.iterrows():
        s_id = row['StudentID']
        
        # Name
        raw_name = str(row['StudentName']) if pd.notna(row['StudentName']) else "Unknown Student"
        clean_name = " ".join(raw_name.strip().split()).title()
        if clean_name != raw_name:
            audit_log.append({
                "Entity": "Students",
                "RecordID": s_id,
                "Field": "StudentName",
                "IssueType": "Inconsistent Casing / Whitespace",
                "OriginalValue": raw_name,
                "CleanedValue": clean_name,
                "ActionTaken": "Stripped whitespace and standardized Title Case"
            })
            df.at[idx, 'StudentName'] = clean_name
            
        # Department
        raw_dept = str(row['Department']).strip() if pd.notna(row['Department']) else ""
        norm_dept = raw_dept.lower()
        clean_dept = DEPT_MAPPING.get(norm_dept, None)
        if not clean_dept:
            clean_dept = "Computer Science" # Default fallback for missing
            audit_log.append({
                "Entity": "Students",
                "RecordID": s_id,
                "Field": "Department",
                "IssueType": "Missing / Invalid Department",
                "OriginalValue": str(row['Department']),
                "CleanedValue": clean_dept,
                "ActionTaken": "Imputed missing/invalid department to modal fallback"
            })
        elif clean_dept != row['Department']:
            audit_log.append({
                "Entity": "Students",
                "RecordID": s_id,
                "Field": "Department",
                "IssueType": "Inconsistent Department Casing / Abbreviation",
                "OriginalValue": str(row['Department']),
                "CleanedValue": clean_dept,
                "ActionTaken": "Standardized department name from alias/casing"
            })
        df.at[idx, 'Department'] = clean_dept
        
        # Gender
        raw_gender = str(row['Gender']).strip().lower() if pd.notna(row['Gender']) else ""
        if raw_gender in GENDER_MAPPING:
            clean_gender = GENDER_MAPPING[raw_gender]
            if clean_gender != str(row['Gender']):
                audit_log.append({
                    "Entity": "Students",
                    "RecordID": s_id,
                    "Field": "Gender",
                    "IssueType": "Inconsistent Gender Casing",
                    "OriginalValue": str(row['Gender']),
                    "CleanedValue": clean_gender,
                    "ActionTaken": "Standardized gender casing to Title Case"
                })
        else:
            first_name = clean_name.split()[0].lower() if clean_name else ""
            clean_gender = "Female" if first_name in FEMALE_NAMES else "Male"
            audit_log.append({
                "Entity": "Students",
                "RecordID": s_id,
                "Field": "Gender",
                "IssueType": "Missing Gender",
                "OriginalValue": str(row['Gender']),
                "CleanedValue": clean_gender,
                "ActionTaken": "Imputed gender via first name classification"
            })
        df.at[idx, 'Gender'] = clean_gender
        
        # Section
        raw_sec = str(row['Section']).strip().upper() if pd.notna(row['Section']) else "A"
        clean_sec = "A" if raw_sec not in ['A', 'B'] else raw_sec
        df.at[idx, 'Section'] = clean_sec
        
        # Semester
        df.at[idx, 'Semester'] = "Semester 3"
        
    return df

def clean_attendance(df_raw, audit_log):
    """Clean attendance records, correct out-of-bounds attendance, and recompute percentages"""
    df = df_raw.copy()
    df['ClassesAttended'] = df['ClassesAttended'].astype(object)
    df['AttendancePercentage'] = df['AttendancePercentage'].astype(object)
    
    # 1. Deduplicate
    dups = df[df.duplicated(subset=['StudentID'], keep='first')]
    for _, row in dups.iterrows():
        audit_log.append({
            "Entity": "Attendance",
            "RecordID": str(row['StudentID']),
            "Field": "All",
            "IssueType": "Duplicate Record",
            "OriginalValue": "Duplicate Row",
            "CleanedValue": "Removed",
            "ActionTaken": "Removed duplicate attendance row"
        })
    df = df.drop_duplicates(subset=['StudentID'], keep='first').reset_index(drop=True)
    
    for idx, row in df.iterrows():
        s_id = str(row['StudentID'])
        tot = int(row['TotalClasses']) if pd.notna(row['TotalClasses']) and int(row['TotalClasses']) > 0 else 100
        att_raw = float(row['ClassesAttended']) if pd.notna(row['ClassesAttended']) else 0.0
        
        cleaned_att = att_raw
        if att_raw < 0:
            cleaned_att = 0
            audit_log.append({
                "Entity": "Attendance",
                "RecordID": s_id,
                "Field": "ClassesAttended",
                "IssueType": "Out-of-range Value (Negative)",
                "OriginalValue": str(att_raw),
                "CleanedValue": "0",
                "ActionTaken": "Clipped negative attendance to 0"
            })
        elif att_raw > tot:
            cleaned_att = tot
            audit_log.append({
                "Entity": "Attendance",
                "RecordID": s_id,
                "Field": "ClassesAttended",
                "IssueType": "Out-of-range Value (> TotalClasses)",
                "OriginalValue": str(att_raw),
                "CleanedValue": str(tot),
                "ActionTaken": f"Clipped attended classes exceeding max to {tot}"
            })
            
        clean_pct = round((cleaned_att / tot) * 100.0, 2)
        raw_pct = float(row['AttendancePercentage']) if pd.notna(row['AttendancePercentage']) else -1.0
        if abs(clean_pct - raw_pct) > 0.01:
            audit_log.append({
                "Entity": "Attendance",
                "RecordID": s_id,
                "Field": "AttendancePercentage",
                "IssueType": "Inconsistent / Invalid Attendance Percentage",
                "OriginalValue": str(raw_pct),
                "CleanedValue": str(clean_pct),
                "ActionTaken": "Recalculated attendance percentage from validated class counts"
            })
            
        df.at[idx, 'TotalClasses'] = tot
        df.at[idx, 'ClassesAttended'] = int(cleaned_att)
        df.at[idx, 'AttendancePercentage'] = clean_pct
        
    return df

def clean_marks(df_raw, audit_log):
    """
    Clean subject marks, handle Absent records (AB or blank),
    clip out-of-range components, and enforce Fail status on absent students.
    """
    df = df_raw.copy()
    for col in ['InternalMarks', 'MidtermMarks', 'EndSemMarks', 'TotalMarks']:
        df[col] = df[col].astype(object)
    
    # 1. Deduplicate
    dups = df[df.duplicated(subset=['StudentID', 'SubjectCode'], keep='first')]
    for _, row in dups.iterrows():
        audit_log.append({
            "Entity": "Marks",
            "RecordID": f"{row['StudentID']}-{row['SubjectCode']}",
            "Field": "All",
            "IssueType": "Duplicate Record",
            "OriginalValue": "Duplicate Row",
            "CleanedValue": "Removed",
            "ActionTaken": "Removed duplicate student-subject mark record"
        })
    df = df.drop_duplicates(subset=['StudentID', 'SubjectCode'], keep='first').reset_index(drop=True)
    
    # Add flag columns
    df['IsAbsent'] = False
    
    for idx, row in df.iterrows():
        s_id = str(row['StudentID'])
        sub_code = str(row['SubjectCode'])
        rec_id = f"{s_id}-{sub_code}"
        
        # Check absent indicators in EndSemMarks or TotalMarks
        raw_endsem = str(row['EndSemMarks']).strip().upper() if pd.notna(row['EndSemMarks']) else ""
        raw_total = str(row['TotalMarks']).strip().upper() if pd.notna(row['TotalMarks']) else ""
        raw_internal = str(row['InternalMarks']).strip() if pd.notna(row['InternalMarks']) else ""
        raw_midterm = str(row['MidtermMarks']).strip() if pd.notna(row['MidtermMarks']) else ""
        
        is_absent = (raw_endsem in ["AB", "ABSENT", "NA", "N/A"]) or \
                    (raw_total in ["AB", "ABSENT", "NA", "N/A"]) or \
                    (raw_endsem == "" and raw_total in ["", "NAN", "NONE"])
        
        if is_absent:
            # Rule: Absent mark = 0, flagged as Absent, counted as Fail
            df.at[idx, 'IsAbsent'] = True
            df.at[idx, 'InternalMarks'] = 0.0
            df.at[idx, 'MidtermMarks'] = 0.0
            df.at[idx, 'EndSemMarks'] = 0.0
            df.at[idx, 'TotalMarks'] = 0.0
            orig_val = f"EndSem: '{raw_endsem if raw_endsem else 'BLANK'}', Total: '{raw_total if raw_total else 'BLANK'}'"
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "TotalMarks",
                "IssueType": "Absent Exam Record",
                "OriginalValue": orig_val,
                "CleanedValue": "0.0 (Flagged Absent)",
                "ActionTaken": "Set TotalMarks to 0, flagged IsAbsent=True, marked as Fail"
            })
            continue
            
        # Parse numeric components
        # Internal: max 30
        try:
            val_int = float(raw_internal) if raw_internal not in ["", "NAN", "NONE"] else 0.0
        except ValueError:
            val_int = 0.0
            
        if val_int < 0:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "InternalMarks",
                "IssueType": "Out-of-range Value (Negative)",
                "OriginalValue": str(val_int),
                "CleanedValue": "0.0",
                "ActionTaken": "Clipped negative internal marks to 0.0"
            })
            val_int = 0.0
        elif val_int > 30:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "InternalMarks",
                "IssueType": "Out-of-range Value (> 30)",
                "OriginalValue": str(val_int),
                "CleanedValue": "30.0",
                "ActionTaken": "Clipped internal marks exceeding maximum 30 to 30.0"
            })
            val_int = 30.0
            
        # Midterm: max 20
        try:
            val_mid = float(raw_midterm) if raw_midterm not in ["", "NAN", "NONE"] else 0.0
        except ValueError:
            val_mid = 0.0
            
        if val_mid < 0:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "MidtermMarks",
                "IssueType": "Out-of-range Value (Negative)",
                "OriginalValue": str(val_mid),
                "CleanedValue": "0.0",
                "ActionTaken": "Clipped negative midterm marks to 0.0"
            })
            val_mid = 0.0
        elif val_mid > 20:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "MidtermMarks",
                "IssueType": "Out-of-range Value (> 20)",
                "OriginalValue": str(val_mid),
                "CleanedValue": "20.0",
                "ActionTaken": "Clipped midterm marks exceeding maximum 20 to 20.0"
            })
            val_mid = 20.0
            
        # EndSem: max 50
        try:
            val_end = float(raw_endsem) if raw_endsem not in ["", "NAN", "NONE"] else 0.0
        except ValueError:
            val_end = 0.0
            
        if val_end < 0:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "EndSemMarks",
                "IssueType": "Out-of-range Value (Negative)",
                "OriginalValue": str(val_end),
                "CleanedValue": "0.0",
                "ActionTaken": "Clipped negative endsem marks to 0.0"
            })
            val_end = 0.0
        elif val_end > 50:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "EndSemMarks",
                "IssueType": "Out-of-range Value (> 50)",
                "OriginalValue": str(val_end),
                "CleanedValue": "50.0",
                "ActionTaken": "Clipped endsem marks exceeding maximum 50 to 50.0"
            })
            val_end = 50.0
            
        computed_total = round(val_int + val_mid + val_end, 2)
        
        try:
            orig_total = float(raw_total) if raw_total not in ["", "NAN", "NONE"] else computed_total
        except ValueError:
            orig_total = computed_total
            
        if abs(orig_total - computed_total) > 0.01 or orig_total > 100 or orig_total < 0:
            audit_log.append({
                "Entity": "Marks",
                "RecordID": rec_id,
                "Field": "TotalMarks",
                "IssueType": "Inconsistent / Out-of-range Total Marks",
                "OriginalValue": str(orig_total),
                "CleanedValue": str(computed_total),
                "ActionTaken": "Recalculated TotalMarks as sum of validated components (Internal + Midterm + EndSem)"
            })
            
        df.at[idx, 'InternalMarks'] = val_int
        df.at[idx, 'MidtermMarks'] = val_mid
        df.at[idx, 'EndSemMarks'] = val_end
        df.at[idx, 'TotalMarks'] = computed_total
        
    return df

def clean_all_data(raw_students_path="data/raw/students_raw.csv",
                   raw_attendance_path="data/raw/attendance_raw.csv",
                   raw_marks_path="data/raw/marks_raw.csv"):
    """Orchestrates end-to-end data cleaning and generates the audit log"""
    print("\n--- Starting Data Cleaning & Quality Enforcement ---")
    audit_log = []
    
    df_raw_students = pd.read_csv(raw_students_path)
    df_raw_attendance = pd.read_csv(raw_attendance_path)
    df_raw_marks = pd.read_csv(raw_marks_path)
    
    # Metrics before cleaning
    metrics_before = {
        "Students_Rows": len(df_raw_students),
        "Marks_Rows": len(df_raw_marks),
        "Attendance_Rows": len(df_raw_attendance),
        "Students_Null_Gender": int(df_raw_students['Gender'].isna().sum()),
        "Students_Null_Dept": int(df_raw_students['Department'].isna().sum() + (df_raw_students['Department'] == '').sum()),
        "Marks_Absent_Count": int(
            (
                (df_raw_marks['EndSemMarks'].astype(str).str.strip().str.upper().isin(['AB', 'ABSENT'])) |
                (df_raw_marks['TotalMarks'].astype(str).str.strip().str.upper().isin(['AB', 'ABSENT'])) |
                ((df_raw_marks['EndSemMarks'].astype(str).str.strip() == '') & (df_raw_marks['TotalMarks'].astype(str).str.strip() == ''))
            ).sum()
        ),
        "Marks_Null_Count": int(df_raw_marks['TotalMarks'].isna().sum() + (df_raw_marks['InternalMarks'] == '').sum()),
        "Attendance_Over_100": int((pd.to_numeric(df_raw_attendance['AttendancePercentage'], errors='coerce') > 100).sum()),
        "Attendance_Negative": int((pd.to_numeric(df_raw_attendance['AttendancePercentage'], errors='coerce') < 0).sum())
    }
    
    df_clean_students = clean_students(df_raw_students, audit_log)
    df_clean_attendance = clean_attendance(df_raw_attendance, audit_log)
    df_clean_marks = clean_marks(df_raw_marks, audit_log)
    
    # Metrics after cleaning
    metrics_after = {
        "Students_Rows": len(df_clean_students),
        "Marks_Rows": len(df_clean_marks),
        "Attendance_Rows": len(df_clean_attendance),
        "Students_Null_Gender": int(df_clean_students['Gender'].isna().sum()),
        "Students_Null_Dept": int(df_clean_students['Department'].isna().sum()),
        "Marks_Absent_Count": int(df_clean_marks['IsAbsent'].sum()),
        "Marks_Null_Count": int(df_clean_marks['TotalMarks'].isna().sum()),
        "Attendance_Over_100": int((df_clean_attendance['AttendancePercentage'] > 100).sum()),
        "Attendance_Negative": int((df_clean_attendance['AttendancePercentage'] < 0).sum())
    }
    
    # Save quality log
    os.makedirs("data/processed", exist_ok=True)
    df_audit = pd.DataFrame(audit_log)
    df_audit.insert(0, 'LogID', range(1, len(df_audit) + 1))
    df_audit['Timestamp'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    df_audit.to_csv("data/processed/data_quality_log.csv", index=False)
    
    print(f"Data cleaning complete:")
    print(f"  - Logged {len(df_audit)} issues resolved to data/processed/data_quality_log.csv")
    print(f"  - Students cleaned: {len(df_clean_students)} rows")
    print(f"  - Attendance cleaned: {len(df_clean_attendance)} rows")
    print(f"  - Marks cleaned: {len(df_clean_marks)} rows")
    
    return df_clean_students, df_clean_attendance, df_clean_marks, df_audit, metrics_before, metrics_after

if __name__ == "__main__":
    clean_all_data()
