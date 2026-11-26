"""
GradeSight: Core Data Processing, Merging, Grading, and KPI Pipeline
Merges cleaned Students, Marks, and Attendance datasets.
Computes:
- Subject-level Letter Grades & Grade Points (10-point scale)
- Aggregated Overall Percentage, Total Marks, and GPA / CGPA
- Standard Competition Ranking (RANK: ties share rank, next rank skipped) and DENSE_RANK
- Result Status (Pass: 0 failed subjects & GPA >= 5.0)
- Attendance Compliance (75% threshold) & 4-Tier Risk Matrix (Safe, Attendance Risk, Academic Risk, Critical)
- Exports clean analytics CSVs and Power BI Star Schema dimension & fact tables.
"""

import os
import sys
import numpy as np
import pandas as pd

# Support both module and standalone execution
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from python.cleaning import clean_all_data
    from python.data_generator import generate_raw_data
except ImportError:
    from cleaning import clean_all_data
    from data_generator import generate_raw_data

def calculate_grade_and_point(marks):
    """
    Standard 10-point Academic Grading Scale:
    A+ : >= 90.0 (10.0, Outstanding)
    A  : >= 80.0 (9.0, Excellent)
    B+ : >= 70.0 (8.0, Very Good)
    B  : >= 60.0 (7.0, Good)
    C  : >= 50.0 (6.0, Average)
    D  : >= 40.0 (5.0, Pass)
    F  : < 40.0  (0.0, Fail)
    """
    if marks is None or pd.isna(marks):
        return 'F', 0.0, 'Fail'
    try:
        val = float(marks)
    except (ValueError, TypeError):
        return 'F', 0.0, 'Fail'
        
    if val >= 90.0:
        return 'A+', 10.0, 'Outstanding'
    elif val >= 80.0:
        return 'A', 9.0, 'Excellent'
    elif val >= 70.0:
        return 'B+', 8.0, 'Very Good'
    elif val >= 60.0:
        return 'B', 7.0, 'Good'
    elif val >= 50.0:
        return 'C', 6.0, 'Average'
    elif val >= 40.0:
        return 'D', 5.0, 'Pass'
    else:
        return 'F', 0.0, 'Fail'

def categorize_attendance(pct):
    """Attendance classification bands based on university regulations"""
    if pct >= 85.0:
        return 'Excellent (>=85%)'
    elif pct >= 75.0:
        return 'Satisfactory (75-84%)'
    elif pct >= 65.0:
        return 'Low / Condonation (65-74%)'
    else:
        return 'Detained / Critical (<65%)'

def assess_risk(row):
    """
    Four-Quadrant Risk Matrix:
    - Critical Risk: Attendance < 75% AND (Overall % < 50% OR Failed Subjects > 0)
    - Attendance Risk: Attendance < 75% AND Academics OK (Overall % >= 50% & 0 Fails)
    - Academic Risk: Attendance >= 75% AND (Overall % < 50% OR Failed Subjects > 0)
    - Safe / Good Standing: Attendance >= 75% AND Academics OK
    """
    is_low_att = row['AttendancePercentage'] < 75.0
    is_low_acad = (row['OverallPercentage'] < 50.0) or (row['SubjectsFailed'] > 0) or (row['GPA'] < 5.0)
    
    if is_low_att and is_low_acad:
        return 'Critical Risk (Acad + Att)'
    elif is_low_acad:
        return 'Academic Risk'
    elif is_low_att:
        return 'Attendance Risk'
    else:
        return 'Safe / Good Standing'

def process_and_merge_data(df_clean_students, df_clean_attendance, df_clean_marks):
    """Core merge and calculation pipeline"""
    print("\n--- Running Grading & Ranking Pipeline ---")
    
    # 1. Subject Grades & Points
    grade_info = df_clean_marks['TotalMarks'].apply(calculate_grade_and_point)
    df_clean_marks['Grade'] = [g[0] for g in grade_info]
    df_clean_marks['GradePoint'] = [g[1] for g in grade_info]
    df_clean_marks['GradeRemarks'] = [g[2] for g in grade_info]
    df_clean_marks['IsSubjectPass'] = (df_clean_marks['TotalMarks'] >= 40.0) & (~df_clean_marks['IsAbsent'])
    
    # 2. Student Aggregations
    student_summary = df_clean_marks.groupby('StudentID').agg(
        TotalSubjects=('SubjectCode', 'count'),
        OverallTotalMarks=('TotalMarks', 'sum'),
        MaxPossibleMarks=('TotalMarks', lambda x: len(x) * 100),
        AverageMarks=('TotalMarks', 'mean'),
        SubjectsFailed=('IsSubjectPass', lambda x: (~x).sum()),
        TotalCredits=('Credits', 'sum'),
        WeightedGradePoints=('TotalMarks', lambda x: sum(df_clean_marks.loc[x.index, 'Credits'] * df_clean_marks.loc[x.index, 'GradePoint']))
    ).reset_index()
    
    student_summary['AverageMarks'] = student_summary['AverageMarks'].round(2)
    student_summary['OverallPercentage'] = (student_summary['OverallTotalMarks'] / student_summary['MaxPossibleMarks'] * 100.0).round(2)
    student_summary['GPA'] = (student_summary['WeightedGradePoints'] / student_summary['TotalCredits']).round(2)
    
    # Merge with demographics and attendance
    df_student_master = df_clean_students.merge(student_summary, on='StudentID', how='inner')
    df_student_master = df_student_master.merge(df_clean_attendance[['StudentID', 'TotalClasses', 'ClassesAttended', 'AttendancePercentage']], on='StudentID', how='inner')
    
    # Final Letter Grade for overall percentage
    final_grade_info = df_student_master['OverallPercentage'].apply(calculate_grade_and_point)
    df_student_master['OverallGrade'] = [g[0] for g in final_grade_info]
    df_student_master['GradeClassification'] = [g[2] for g in final_grade_info]
    
    # Result Status: Passed only if zero subject failures AND GPA >= 5.0
    df_student_master['ResultStatus'] = np.where(
        (df_student_master['SubjectsFailed'] == 0) & (df_student_master['GPA'] >= 5.0),
        'Passed',
        'Failed'
    )
    
    # Attendance eligibility & status
    df_student_master['IsExamEligible'] = df_student_master['AttendancePercentage'] >= 75.0
    df_student_master['AttendanceStatus'] = df_student_master['AttendancePercentage'].apply(categorize_attendance)
    
    # Risk categorization
    df_student_master['RiskCategory'] = df_student_master.apply(assess_risk, axis=1)
    
    # Ranking Calculation:
    # Standard Competition Ranking ('min'): Ties share rank, next rank is skipped (1, 2, 2, 4...)
    # Dense Ranking ('dense'): Ties share rank, next rank is NOT skipped (1, 2, 2, 3...)
    df_student_master['Rank'] = df_student_master['OverallPercentage'].rank(ascending=False, method='min').astype(int)
    df_student_master['DenseRank'] = df_student_master['OverallPercentage'].rank(ascending=False, method='dense').astype(int)
    
    # Department-level ranking
    df_student_master['DeptRank'] = df_student_master.groupby('Department')['OverallPercentage'].rank(ascending=False, method='min').astype(int)
    
    # Sort by overall rank ascending
    df_student_master = df_student_master.sort_values(by=['Rank', 'StudentID']).reset_index(drop=True)
    
    # Enrich detailed marks
    df_detailed = df_clean_marks.merge(
        df_student_master[['StudentID', 'StudentName', 'Department', 'Section', 'Semester', 'OverallPercentage', 'GPA', 'OverallGrade', 'ResultStatus', 'RiskCategory', 'AttendancePercentage', 'IsExamEligible', 'Rank']],
        on='StudentID',
        how='inner'
    )
    
    # Save processed outputs
    os.makedirs("data/processed", exist_ok=True)
    df_student_master.to_csv("data/processed/student_performance_summary.csv", index=False)
    df_detailed.to_csv("data/processed/student_detailed_scores.csv", index=False)
    
    # Generate Low Attendance List (Attendance < 75%, sorted lowest first)
    low_att_df = df_student_master[df_student_master['AttendancePercentage'] < 75.0].sort_values(by='AttendancePercentage', ascending=True)
    low_att_export = low_att_df[['StudentID', 'StudentName', 'Department', 'Section', 'AttendancePercentage', 'OverallPercentage', 'GPA', 'ResultStatus', 'RiskCategory', 'IsExamEligible']]
    low_att_export.to_csv("data/processed/low_attendance_list.csv", index=False)
    print(f"  - Produced low attendance list: {len(low_att_export)} students (<75% attendance) at data/processed/low_attendance_list.csv")
    
    # Export Power BI Star Schema Tables
    export_star_schema(df_student_master, df_detailed)
    
    print(f" Pipeline successfully processed {len(df_student_master)} students:")
    print(f"   Pass Rate: {(df_student_master['ResultStatus'] == 'Passed').mean()*100:.2f}%")
    print(f"   Average GPA: {df_student_master['GPA'].mean():.2f}")
    print(f"   Average Attendance: {df_student_master['AttendancePercentage'].mean():.2f}%")
    print(f"   At-Risk Count: {(df_student_master['RiskCategory'] != 'Safe / Good Standing').sum()}")
    
    return df_student_master, df_detailed, low_att_export

def export_star_schema(df_students_summary, df_detailed):
    """
    Exports clean, production-ready Star Schema tables for Power BI into power_bi/data/:
    - Dim_Student
    - Dim_Subject
    - Dim_Department
    - Dim_Date / Dim_Semester
    - Fact_Marks
    - Fact_Attendance
    """
    os.makedirs("power_bi/data", exist_ok=True)
    
    # Dim_Student
    dim_student = df_students_summary[[
        'StudentID', 'StudentName', 'Gender', 'Department', 'Section', 'Semester'
    ]].drop_duplicates().reset_index(drop=True)
    dim_student.to_csv("power_bi/data/Dim_Student.csv", index=False)
    
    # Dim_Subject
    dim_subject = df_detailed[[
        'SubjectCode', 'SubjectName', 'Credits'
    ]].drop_duplicates().reset_index(drop=True)
    dim_subject.to_csv("power_bi/data/Dim_Subject.csv", index=False)
    
    # Dim_Department
    depts = df_students_summary['Department'].unique()
    dim_dept = pd.DataFrame({
        'DepartmentID': range(1, len(depts) + 1),
        'DepartmentName': depts,
        'FacultyHead': [f"Prof. {d.split()[0]} Chair" for d in depts]
    })
    dim_dept.to_csv("power_bi/data/Dim_Department.csv", index=False)
    
    # Dim_Date / Academic Calendar
    months = ['August', 'September', 'October', 'November']
    dim_date = pd.DataFrame({
        'MonthID': [8, 9, 10, 11],
        'MonthName': months,
        'AcademicYear': '2024-2025',
        'Semester': 'Semester 3',
        'WorkingDays': [25, 25, 25, 25]
    })
    dim_date.to_csv("power_bi/data/Dim_Date.csv", index=False)
    
    # Fact_Marks
    fact_marks = df_detailed[[
        'StudentID', 'SubjectCode', 'InternalMarks', 'MidtermMarks', 'EndSemMarks',
        'TotalMarks', 'Grade', 'GradePoint', 'IsSubjectPass', 'IsAbsent'
    ]].copy()
    fact_marks.insert(0, 'MarkFactID', range(1, len(fact_marks) + 1))
    fact_marks.to_csv("power_bi/data/Fact_Marks.csv", index=False)
    
    # Fact_Attendance (Aggregated & Monthly if available)
    fact_attendance = df_students_summary[[
        'StudentID', 'TotalClasses', 'ClassesAttended', 'AttendancePercentage', 'IsExamEligible', 'AttendanceStatus'
    ]].copy()
    fact_attendance.insert(0, 'AttendanceFactID', range(1, len(fact_attendance) + 1))
    fact_attendance.to_csv("power_bi/data/Fact_Attendance.csv", index=False)
    
    # Also replicate main summary for Power BI direct use
    df_students_summary.to_csv("power_bi/data/student_performance_summary.csv", index=False)
    df_detailed.to_csv("power_bi/data/student_detailed_scores.csv", index=False)
    print(" Exported Star Schema tables to power_bi/data/")

def run_pipeline():
    """End-to-end execution: generation -> cleaning -> processing -> export"""
    # 1. Generate Raw Data if not present or regenerate
    generate_raw_data(num_students=500)
    # 2. Clean and Log
    clean_stud, clean_att, clean_marks, audit_df, before_m, after_m = clean_all_data()
    # 3. Process and Grade
    summary_df, detailed_df, low_att_df = process_and_merge_data(clean_stud, clean_att, clean_marks)
    return summary_df, detailed_df, low_att_df, audit_df, before_m, after_m

if __name__ == "__main__":
    run_pipeline()
