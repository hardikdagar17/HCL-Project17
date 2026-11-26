"""
GradeSight: Hand-Check Verification Suite
Compares 20 deterministic hand-calculated benchmark student records
against:
1. The Python Data Pipeline output (student_performance_summary.csv)
2. The SQLite PL/SQL Simulation output (STUDENT_RESULTS table)

Ensures 100% concordance across all 20 edge-case and boundary students:
- Absent marks (AB -> 0, Fail)
- Attendance threshold boundaries (74.0% vs 75.0%)
- Standard competition ranking ties (1224 rank sharing)
- Grade scale boundary thresholds (39, 40, 50, 60, 70, 80, 90)
"""

import os
import sqlite3
import pytest
import pandas as pd

HAND_CHECK_CSV = "tests/hand_check_20_students.csv"
PIPELINE_SUMMARY_CSV = "data/processed/student_performance_summary.csv"
SQLITE_DB_PATH = "data/processed/academic_records.db"

@pytest.fixture(scope="module")
def benchmark_data():
    """Load benchmark ground truth hand-check dataset"""
    assert os.path.exists(HAND_CHECK_CSV), f"Benchmark CSV not found: {HAND_CHECK_CSV}"
    df = pd.read_csv(HAND_CHECK_CSV)
    assert len(df) == 20, f"Expected 20 benchmark students, got {len(df)}"
    return df

@pytest.fixture(scope="module")
def pipeline_data():
    """Load Python pipeline output"""
    assert os.path.exists(PIPELINE_SUMMARY_CSV), f"Pipeline CSV not found: {PIPELINE_SUMMARY_CSV}"
    df = pd.read_csv(PIPELINE_SUMMARY_CSV)
    return df.set_index("StudentID")

@pytest.fixture(scope="module")
def sql_procedure_data():
    """Load SQLite PL/SQL procedure output"""
    assert os.path.exists(SQLITE_DB_PATH), f"SQLite DB not found: {SQLITE_DB_PATH}"
    conn = sqlite3.connect(SQLITE_DB_PATH)
    query = """
    SELECT 
        student_id as StudentID,
        overall_percentage as OverallPercentage,
        cgpa as GPA,
        final_grade as OverallGrade,
        result_status as ResultStatus,
        attendance_pct as AttendancePercentage,
        risk_category as RiskCategory,
        rank as Rank,
        dense_rank as DenseRank
    FROM STUDENT_RESULTS
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df.set_index("StudentID")

def test_hand_check_count(benchmark_data):
    """Verify exactly 20 students are evaluated in the benchmark"""
    assert len(benchmark_data) == 20

def test_python_pipeline_matches_hand_check(benchmark_data, pipeline_data):
    """Verify all 20 students match Python data pipeline output exactly"""
    for _, row in benchmark_data.iterrows():
        s_id = row['StudentID']
        assert s_id in pipeline_data.index, f"Student {s_id} missing from Python pipeline output"
        actual = pipeline_data.loc[s_id]
        
        # Check overall percentage
        assert abs(actual['OverallPercentage'] - row['OverallPercentage']) < 0.05, \
            f"[{s_id}] Percentage mismatch: Expected {row['OverallPercentage']}, got {actual['OverallPercentage']}"
            
        # Check GPA
        assert abs(actual['GPA'] - row['ExpectedGPA']) < 0.05, \
            f"[{s_id}] GPA mismatch: Expected {row['ExpectedGPA']}, got {actual['GPA']}"
            
        # Check Grade
        assert actual['OverallGrade'] == row['ExpectedGrade'], \
            f"[{s_id}] Grade mismatch: Expected {row['ExpectedGrade']}, got {actual['OverallGrade']}"
            
        # Check Result Status
        assert actual['ResultStatus'] == row['ExpectedStatus'], \
            f"[{s_id}] Status mismatch: Expected {row['ExpectedStatus']}, got {actual['ResultStatus']}"
            
        # Check Risk Category
        assert actual['RiskCategory'] == row['ExpectedRiskCategory'], \
            f"[{s_id}] Risk mismatch: Expected {row['ExpectedRiskCategory']}, got {actual['RiskCategory']}"
            
        # Check Attendance Percentage
        assert abs(actual['AttendancePercentage'] - row['AttendancePercentage']) < 0.05, \
            f"[{s_id}] Attendance mismatch: Expected {row['AttendancePercentage']}, got {actual['AttendancePercentage']}"

def test_sql_procedure_matches_hand_check(benchmark_data, sql_procedure_data):
    """Verify all 20 students match SQLite PL/SQL procedure output exactly"""
    for _, row in benchmark_data.iterrows():
        s_id = row['StudentID']
        assert s_id in sql_procedure_data.index, f"Student {s_id} missing from SQL procedure output"
        actual = sql_procedure_data.loc[s_id]
        
        # Check overall percentage
        assert abs(actual['OverallPercentage'] - row['OverallPercentage']) < 0.05, \
            f"[{s_id} SQL] Percentage mismatch: Expected {row['OverallPercentage']}, got {actual['OverallPercentage']}"
            
        # Check CGPA
        assert abs(actual['GPA'] - row['ExpectedGPA']) < 0.05, \
            f"[{s_id} SQL] GPA mismatch: Expected {row['ExpectedGPA']}, got {actual['GPA']}"
            
        # Check Final Grade
        assert actual['OverallGrade'] == row['ExpectedGrade'], \
            f"[{s_id} SQL] Grade mismatch: Expected {row['ExpectedGrade']}, got {actual['OverallGrade']}"
            
        # Check Result Status
        assert actual['ResultStatus'] == row['ExpectedStatus'], \
            f"[{s_id} SQL] Status mismatch: Expected {row['ExpectedStatus']}, got {actual['ResultStatus']}"
            
        # Check Risk Category
        assert actual['RiskCategory'] == row['ExpectedRiskCategory'], \
            f"[{s_id} SQL] Risk mismatch: Expected {row['ExpectedRiskCategory']}, got {actual['RiskCategory']}"

def test_python_and_sql_procedure_perfect_concordance(pipeline_data, sql_procedure_data, benchmark_data):
    """Verify that Python and SQLite procedure yield identical evaluations across all 20 benchmark students"""
    for _, row in benchmark_data.iterrows():
        s_id = row['StudentID']
        py_row = pipeline_data.loc[s_id]
        sql_row = sql_procedure_data.loc[s_id]
        
        assert py_row['OverallGrade'] == sql_row['OverallGrade']
        assert py_row['ResultStatus'] == sql_row['ResultStatus']
        assert py_row['RiskCategory'] == sql_row['RiskCategory']
        assert abs(py_row['GPA'] - sql_row['GPA']) < 0.01
        assert abs(py_row['OverallPercentage'] - sql_row['OverallPercentage']) < 0.01

def test_edge_case_absent_mark(pipeline_data):
    """STU2024011 was absent in CS301 -> Must be Failed and Academic Risk"""
    stu = pipeline_data.loc['STU2024011']
    assert stu['ResultStatus'] == 'Failed'
    assert stu['RiskCategory'] == 'Academic Risk'

def test_edge_case_low_attendance(pipeline_data):
    """STU2024010 has 62% attendance (<75%) and passing grades -> Attendance Risk and Ineligible"""
    stu = pipeline_data.loc['STU2024010']
    assert stu['AttendancePercentage'] < 75.0
    assert stu['IsExamEligible'] == False
    assert stu['RiskCategory'] == 'Attendance Risk'
    assert stu['ResultStatus'] == 'Passed'

def test_edge_case_critical_risk(pipeline_data):
    """STU2024012 has 55% attendance and 39.33% score -> Critical Risk"""
    stu = pipeline_data.loc['STU2024012']
    assert stu['AttendancePercentage'] < 75.0
    assert stu['OverallPercentage'] < 50.0
    assert stu['RiskCategory'] == 'Critical Risk (Acad + Att)'
    assert stu['ResultStatus'] == 'Failed'

def test_edge_case_rank_tie_standard_competition(pipeline_data):
    """
    STU2024002, STU2024008, and STU2024009 have identical 80.00% overall score.
    Under Standard Competition Ranking (RANK), all three must share the identical rank (78).
    """
    r2 = pipeline_data.loc['STU2024002', 'Rank']
    r8 = pipeline_data.loc['STU2024008', 'Rank']
    r9 = pipeline_data.loc['STU2024009', 'Rank']
    assert r2 == r8 == r9 == 78, f"Expected shared rank 78, got {r2}, {r8}, {r9}"

def test_edge_case_boundary_marks(pipeline_data):
    """Verify strict adherence to 10-point scale boundary values"""
    # 90% boundary -> A+
    assert pipeline_data.loc['STU2024001', 'OverallGrade'] == 'A+'
    # 89.83% boundary -> A (not A+)
    assert pipeline_data.loc['STU2024017', 'OverallGrade'] == 'A'
    # 80% boundary -> A
    assert pipeline_data.loc['STU2024002', 'OverallGrade'] == 'A'
    # 79.83% boundary -> B+ (not A)
    assert pipeline_data.loc['STU2024015', 'OverallGrade'] == 'B+'
    # 40% boundary pass -> D
    assert pipeline_data.loc['STU2024006', 'OverallGrade'] == 'D'
    assert pipeline_data.loc['STU2024006', 'ResultStatus'] == 'Passed'
    # 39% subject fail -> Failed
    assert pipeline_data.loc['STU2024007', 'ResultStatus'] == 'Failed'
