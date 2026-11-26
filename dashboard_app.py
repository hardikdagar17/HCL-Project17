"""
GradeSight: Interactive Web Dashboard & Report Viewer
Production-grade educational analytics portal mimicking Power BI functionality.
Features:
- Global Slicers: Department, Semester, Section, Risk Category
- Executive KPI Callout Ribbon
- Interactive Tabbed Navigation:
    1. Executive Overview & KPIs
    2. Pass Rate & Multi-Level Drill-Down (Department -> Class Section -> Student)
    3. Academic Toppers & Merit Leaderboard (With Standard Competition Rank & Tie Handling)
    4. Low-Attendance Action Registry (<75% Cutoff, Sortable & Searchable)
    5. Risk Matrix & Attendance vs Academic Performance Scatter
- Cohesive Executive Theme: #1e3a8a (Navy), #3b82f6 (Blue), #10b981 (Green), #f59e0b (Amber), #ef4444 (Red)
"""

import os
import json
import pandas as pd
from http.server import HTTPServer, SimpleHTTPRequestHandler

SUMMARY_PATH = "data/processed/student_performance_summary.csv"
DETAILED_PATH = "data/processed/student_detailed_scores.csv"
LOW_ATT_PATH = "data/processed/low_attendance_list.csv"

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GradeSight: Student Performance & Attendance Analytics</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --primary: #1e3a8a;
            --primary-light: #3b82f6;
            --primary-dark: #172554;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --purple: #8b5cf6;
            --bg: #f8fafc;
            --card-bg: #ffffff;
            --text-dark: #0f172a;
            --text-muted: #64748b;
            --border: #e2e8f0;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
        }

        body {
            background-color: var(--bg);
            color: var(--text-dark);
            padding: 24px;
            max-width: 1440px;
            margin: 0 auto;
        }

        /* Top Header */
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 16px;
            border-bottom: 1px solid var(--border);
            flex-wrap: wrap;
            gap: 16px;
        }

        .header h1 {
            font-size: 26px;
            font-weight: 800;
            color: var(--primary);
            letter-spacing: -0.5px;
        }

        .header p {
            color: var(--text-muted);
            font-size: 13px;
            margin-top: 4px;
        }

        /* Slicers Ribbon */
        .slicers-bar {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            align-items: center;
            background: #ffffff;
            padding: 12px 18px;
            border-radius: 10px;
            border: 1px solid var(--border);
            margin-bottom: 20px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        }

        .slicer-group {
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .slicer-group label {
            font-size: 12px;
            font-weight: 600;
            color: var(--text-muted);
            text-transform: uppercase;
        }

        .slicer-group select, .slicer-group input {
            padding: 6px 12px;
            border-radius: 6px;
            border: 1px solid var(--border);
            background: #f8fafc;
            font-size: 13px;
            color: var(--text-dark);
            outline: none;
            cursor: pointer;
        }

        .slicer-group select:focus, .slicer-group input:focus {
            border-color: var(--primary-light);
            background: #ffffff;
        }

        /* Tab Navigation */
        .tabs {
            display: flex;
            gap: 8px;
            margin-bottom: 20px;
            border-bottom: 2px solid var(--border);
            padding-bottom: 0;
            overflow-x: auto;
        }

        .tab-btn {
            padding: 10px 18px;
            font-size: 13px;
            font-weight: 600;
            color: var(--text-muted);
            background: none;
            border: none;
            border-bottom: 3px solid transparent;
            cursor: pointer;
            transition: all 0.2s ease;
            white-space: nowrap;
        }

        .tab-btn:hover {
            color: var(--primary-light);
        }

        .tab-btn.active {
            color: var(--primary);
            border-bottom-color: var(--primary);
            background: rgba(30, 58, 138, 0.04);
            border-radius: 6px 6px 0 0;
        }

        /* KPI Cards Ribbon */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 14px;
            margin-bottom: 24px;
        }

        .kpi-card {
            background: var(--card-bg);
            padding: 16px 18px;
            border-radius: 10px;
            border: 1px solid var(--border);
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
            position: relative;
            overflow: hidden;
        }

        .kpi-card::before {
            content: "";
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: 4px;
            background: var(--primary-light);
        }

        .kpi-card.success::before { background: var(--success); }
        .kpi-card.warning::before { background: var(--warning); }
        .kpi-card.danger::before { background: var(--danger); }
        .kpi-card.purple::before { background: var(--purple); }

        .kpi-label {
            font-size: 11px;
            font-weight: 700;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .kpi-val {
            font-size: 24px;
            font-weight: 800;
            color: var(--text-dark);
            margin-top: 4px;
        }

        .kpi-sub {
            font-size: 11px;
            color: var(--text-muted);
            margin-top: 3px;
        }

        /* Content Views */
        .tab-content {
            display: none;
        }

        .tab-content.active {
            display: block;
        }

        /* Grid layouts */
        .grid-2 {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 24px;
        }

        .grid-1 {
            display: grid;
            grid-template-columns: 1fr;
            gap: 20px;
            margin-bottom: 24px;
        }

        .card {
            background: var(--card-bg);
            border-radius: 10px;
            border: 1px solid var(--border);
            padding: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }

        .card h2 {
            font-size: 15px;
            font-weight: 700;
            margin-bottom: 14px;
            color: var(--primary);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        /* Tables */
        .table-responsive {
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }

        th {
            background: #f1f5f9;
            color: var(--text-muted);
            font-weight: 700;
            text-align: left;
            padding: 10px 12px;
            border-bottom: 1px solid var(--border);
            white-space: nowrap;
        }

        td {
            padding: 10px 12px;
            border-bottom: 1px solid var(--border);
        }

        tr:hover td {
            background: #f8fafc;
        }

        /* Badges */
        .badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 9999px;
            font-size: 11px;
            font-weight: 700;
            white-space: nowrap;
        }

        .badge-safe { background: #dcfce7; color: #15803d; }
        .badge-att { background: #dbeafe; color: #1d4ed8; }
        .badge-acad { background: #fef3c7; color: #b45309; }
        .badge-crit { background: #fee2e2; color: #b91c1c; }
        .badge-pass { background: #dcfce7; color: #15803d; }
        .badge-fail { background: #fee2e2; color: #b91c1c; }
        .badge-rank { background: #ede9fe; color: #6d28d9; }

        /* Toppers Grid */
        .toppers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }

        .topper-card {
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border: 1px solid #cbd5e1;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.04);
            position: relative;
        }

        .topper-badge {
            position: absolute;
            top: 14px;
            right: 14px;
            background: #fef08a;
            color: #854d0e;
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 800;
        }

        .topper-dept {
            font-size: 11px;
            font-weight: 700;
            color: var(--primary-light);
            text-transform: uppercase;
        }

        .topper-name {
            font-size: 16px;
            font-weight: 800;
            color: var(--text-dark);
            margin: 4px 0;
        }

        .topper-stat {
            font-size: 13px;
            color: var(--text-muted);
            margin-top: 6px;
        }

        /* Drilldown Breadcrumb */
        .breadcrumb {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 14px;
            font-size: 13px;
            color: var(--text-muted);
        }

        .breadcrumb span {
            cursor: pointer;
            color: var(--primary-light);
            font-weight: 600;
        }

        .breadcrumb span:hover {
            text-decoration: underline;
        }

        /* 2x2 Risk Matrix Grid */
        .risk-matrix-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
            margin-bottom: 24px;
        }

        .matrix-quad {
            background: #ffffff;
            border-radius: 10px;
            padding: 18px 20px;
            border: 1px solid var(--border);
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
            position: relative;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }

        .matrix-quad:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 6px rgba(0,0,0,0.06);
        }

        .matrix-quad.quad-acad {
            border-left: 5px solid #f59e0b;
            background: #fffdf5;
        }

        .matrix-quad.quad-safe {
            border-left: 5px solid #10b981;
            background: #f0fdf4;
        }

        .matrix-quad.quad-crit {
            border-left: 5px solid #ef4444;
            background: #fef2f2;
        }

        .matrix-quad.quad-att {
            border-left: 5px solid #3b82f6;
            background: #eff6ff;
        }

        .quad-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }

        .quad-coords {
            font-size: 11px;
            color: var(--text-muted);
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .quad-count-row {
            display: flex;
            align-items: baseline;
            gap: 8px;
            margin: 6px 0;
        }

        .quad-count {
            font-size: 32px;
            font-weight: 800;
            color: var(--text-dark);
            line-height: 1;
        }

        .quad-pct {
            font-size: 14px;
            font-weight: 700;
            color: var(--text-muted);
        }

        .quad-stats {
            font-size: 12px;
            color: var(--text-muted);
            margin-bottom: 10px;
        }

        .quad-action {
            font-size: 12px;
            font-weight: 600;
            padding-top: 8px;
            border-top: 1px dashed var(--border);
            color: var(--text-dark);
        }
    </style>
</head>
<body>

    <!-- Header -->
    <div class="header">
        <div>
            <h1>GradeSight Analytics Portal</h1>
            <p>HCL Tech Data Analyst Project &middot; Python Pipeline &middot; Oracle PL/SQL &middot; Power BI Model &middot; Author: Hardik Dagar</p>
        </div>
    </div>

    <!-- Slicers Ribbon -->
    <div class="slicers-bar">
        <div class="slicer-group">
            <label for="deptSlicer">Dept:</label>
            <select id="deptSlicer" onchange="applyGlobalFilters()">
                <option value="ALL">All Departments</option>
            </select>
        </div>
        <div class="slicer-group">
            <label for="semSlicer">Semester:</label>
            <select id="semSlicer" onchange="applyGlobalFilters()">
                <option value="ALL">All Semesters</option>
                <option value="Semester 3" selected>Semester 3</option>
            </select>
        </div>
        <div class="slicer-group">
            <label for="secSlicer">Section:</label>
            <select id="secSlicer" onchange="applyGlobalFilters()">
                <option value="ALL">All Sections</option>
                <option value="A">Section A</option>
                <option value="B">Section B</option>
            </select>
        </div>
        <div class="slicer-group">
            <label for="riskSlicer">Risk:</label>
            <select id="riskSlicer" onchange="applyGlobalFilters()">
                <option value="ALL">All Risk Tiers</option>
                <option value="Safe / Good Standing">Safe / Good Standing</option>
                <option value="Attendance Risk">Attendance Risk</option>
                <option value="Academic Risk">Academic Risk</option>
                <option value="Critical Risk (Acad + Att)">Critical Risk</option>
            </select>
        </div>
        <div class="slicer-group" style="margin-left: auto;">
            <input type="text" id="searchBox" placeholder="Search student ID / name..." onkeyup="applyGlobalFilters()">
        </div>
    </div>

    <!-- KPI Ribbon -->
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Total Enrolled</div>
            <div class="kpi-val" id="kpi-total">0</div>
            <div class="kpi-sub" id="kpi-sub-enrolled">Students Evaluated</div>
        </div>
        <div class="kpi-card success">
            <div class="kpi-label">Pass Rate</div>
            <div class="kpi-val" id="kpi-pass-rate">0.0%</div>
            <div class="kpi-sub" id="kpi-passed-count">0 of 0 Passed</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Class Avg Score</div>
            <div class="kpi-val" id="kpi-avg-score">0.0%</div>
            <div class="kpi-sub" id="kpi-avg-gpa">Class Avg GPA: 0.00</div>
        </div>
        <div class="kpi-card warning">
            <div class="kpi-label">Avg Attendance</div>
            <div class="kpi-val" id="kpi-avg-att">0.0%</div>
            <div class="kpi-sub" id="kpi-exam-eligible">0 Eligible (&ge;75%)</div>
        </div>
        <div class="kpi-card purple">
            <div class="kpi-label">Exam-Eligible %</div>
            <div class="kpi-val" id="kpi-eligible-pct">0.0%</div>
            <div class="kpi-sub" id="kpi-short-att-count">0 Short Attendance</div>
        </div>
        <div class="kpi-card danger">
            <div class="kpi-label">At-Risk Count</div>
            <div class="kpi-val" id="kpi-risk-count">0</div>
            <div class="kpi-sub" id="kpi-crit-count">0 Critical Risks</div>
        </div>
    </div>

    <!-- Tab Bar -->
    <div class="tabs">
        <button class="tab-btn active" onclick="switchTab('overview')">1. Executive Overview & KPIs</button>
        <button class="tab-btn" onclick="switchTab('drilldown')">2. Pass Rate & Department Drill-Down</button>
        <button class="tab-btn" onclick="switchTab('toppers')">3. Academic Toppers & Merit (Tie Handling)</button>
        <button class="tab-btn" onclick="switchTab('lowattendance')">4. Low-Attendance Action Registry (&lt;75%)</button>
        <button class="tab-btn" onclick="switchTab('scatter')">5. Risk Quadrants & Correlation</button>
    </div>

    <!-- TAB 1: EXECUTIVE OVERVIEW -->
    <div id="tab-overview" class="tab-content active">
        <div class="grid-2">
            <div class="card">
                <h2>10-Point Grade Scale Distribution</h2>
                <div style="height: 280px;">
                    <canvas id="gradeChart"></canvas>
                </div>
            </div>
            <div class="card">
                <h2>Risk Matrix Cohort Distribution</h2>
                <div style="height: 280px;">
                    <canvas id="riskDonutChart"></canvas>
                </div>
            </div>
        </div>
        <div class="grid-1">
            <div class="card">
                <h2>Department Performance & Compliance Comparison</h2>
                <div style="height: 300px;">
                    <canvas id="deptBarChart"></canvas>
                </div>
            </div>
        </div>
    </div>

    <!-- TAB 2: PASS RATE & DRILL-DOWN -->
    <div id="tab-drilldown" class="tab-content">
        <div class="card">
            <h2>
                Interactive Drill-Down: Department &rarr; Class Section &rarr; Students
                <span id="drilldown-status" style="font-size: 12px; font-weight: normal; color: var(--text-muted);">Click any department row to drill into sections</span>
            </h2>
            <div class="breadcrumb" id="breadcrumbNav">
                <strong>Current View:</strong> <span onclick="resetDrilldown()">All Departments</span>
            </div>
            <div class="table-responsive">
                <table id="drilldownTable">
                    <thead id="drilldownHeader">
                    </thead>
                    <tbody id="drilldownBody">
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- TAB 3: TOPPERS & MERIT -->
    <div id="tab-toppers" class="tab-content">
        <div class="card" style="margin-bottom: 20px;">
            <h2>Department Academic Toppers (Window Function Tie Handling)</h2>
            <p style="font-size: 13px; color: var(--text-muted); margin-bottom: 16px;">
                Identified via SQL <code>RANK() OVER (PARTITION BY Department ORDER BY OverallPercentage DESC) = 1</code>.
                Tied students share the top rank without arbitrary tie-breaking.
            </p>
            <div class="toppers-grid" id="toppersGrid">
            </div>
        </div>

        <div class="card">
            <h2>College Merit Leaderboard (Top 20 with Standard vs Dense Rank)</h2>
            <div class="table-responsive">
                <table>
                    <thead>
                        <tr>
                            <th>Standard Rank</th>
                            <th>Dense Rank</th>
                            <th>Student ID</th>
                            <th>Name</th>
                            <th>Department</th>
                            <th>Section</th>
                            <th>Overall %</th>
                            <th>GPA</th>
                            <th>Letter Grade</th>
                            <th>Attendance %</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody id="toppersTableBody">
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- TAB 4: LOW ATTENDANCE -->
    <div id="tab-lowattendance" class="tab-content">
        <div class="card">
            <h2>
                Low-Attendance Action Registry (&lt; 75.0% Mandatory Cutoff)
                <span id="lowAttCountBadge" class="badge badge-crit">0 Students</span>
            </h2>
            <p style="font-size: 13px; color: var(--text-muted); margin-bottom: 16px;">
                Chronologically ordered lowest attendance first for administrative condonation or debarment processing.
            </p>
            <div class="table-responsive">
                <table>
                    <thead>
                        <tr>
                            <th>Student ID</th>
                            <th>Name</th>
                            <th>Department</th>
                            <th>Section</th>
                            <th>Classes Attended</th>
                            <th>Total Classes</th>
                            <th>Attendance %</th>
                            <th>Overall %</th>
                            <th>GPA</th>
                            <th>Result Status</th>
                            <th>Risk Tier</th>
                            <th>Admin Action</th>
                        </tr>
                    </thead>
                    <tbody id="lowAttTableBody">
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- TAB 5: SCATTER & RISK MATRIX -->
    <div id="tab-scatter" class="tab-content">
        <div class="card" style="margin-bottom: 20px;">
            <h2>
                Four-Quadrant Risk Matrix Architecture
                <span style="font-size: 12px; font-weight: normal; color: var(--text-muted);">Institutional early-warning triage classification</span>
            </h2>
            <p style="font-size: 13px; color: var(--text-muted); margin-bottom: 16px;">
                Categorizes all enrolled students based on attendance threshold (75.0%) and academic performance (50.0% marks / zero subject arrears).
            </p>
            <div class="risk-matrix-grid">
                <div class="matrix-quad quad-acad">
                    <div class="quad-top">
                        <span class="badge badge-acad">ACADEMIC RISK</span>
                        <span class="quad-coords">&ge; 75% Att &middot; &lt; 50% Score</span>
                    </div>
                    <div class="quad-count-row">
                        <span class="quad-count" id="quad-acad-count">0</span>
                        <span class="quad-pct" id="quad-acad-pct">(0.0%)</span>
                    </div>
                    <div class="quad-stats" id="quad-acad-stats">Avg Score: 0.0% &middot; Avg GPA: 0.00 &middot; Avg Att: 0.0%</div>
                    <div class="quad-action">Mandatory remedial coaching, peer mentoring & supplementary lab practice</div>
                </div>

                <div class="matrix-quad quad-safe">
                    <div class="quad-top">
                        <span class="badge badge-safe">SAFE / GOOD STANDING</span>
                        <span class="quad-coords">&ge; 75% Att &middot; &ge; 50% Score</span>
                    </div>
                    <div class="quad-count-row">
                        <span class="quad-count" id="quad-safe-count">0</span>
                        <span class="quad-pct" id="quad-safe-pct">(0.0%)</span>
                    </div>
                    <div class="quad-stats" id="quad-safe-stats">Avg Score: 0.0% &middot; Avg GPA: 0.00 &middot; Avg Att: 0.0%</div>
                    <div class="quad-action">Honors curriculum, research mentorship & campus recruitment fast-track</div>
                </div>

                <div class="matrix-quad quad-crit">
                    <div class="quad-top">
                        <span class="badge badge-crit">CRITICAL RISK</span>
                        <span class="quad-coords">&lt; 75% Att &middot; &lt; 50% Score</span>
                    </div>
                    <div class="quad-count-row">
                        <span class="quad-count" id="quad-crit-count">0</span>
                        <span class="quad-pct" id="quad-crit-pct">(0.0%)</span>
                    </div>
                    <div class="quad-stats" id="quad-crit-stats">Avg Score: 0.0% &middot; Avg GPA: 0.00 &middot; Avg Att: 0.0%</div>
                    <div class="quad-action">Urgent Dean's counsel, parental notification & academic condonation review</div>
                </div>

                <div class="matrix-quad quad-att">
                    <div class="quad-top">
                        <span class="badge badge-att">ATTENDANCE RISK</span>
                        <span class="quad-coords">&lt; 75% Att &middot; &ge; 50% Score</span>
                    </div>
                    <div class="quad-count-row">
                        <span class="quad-count" id="quad-att-count">0</span>
                        <span class="quad-pct" id="quad-att-pct">(0.0%)</span>
                    </div>
                    <div class="quad-stats" id="quad-att-stats">Avg Score: 0.0% &middot; Avg GPA: 0.00 &middot; Avg Att: 0.0%</div>
                    <div class="quad-action">Statutory exam debarment warning & mandatory attendance makeup clinics</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>
                Attendance vs Academic Score Correlation (Power BI Scatter Simulation)
                <span style="font-size: 12px; font-weight: normal; color: var(--text-muted);">Points colored by risk category &middot; Hover for student profile</span>
            </h2>
            <p style="font-size: 13px; color: var(--text-muted); margin-bottom: 16px;">
                Correlates Attendance % (Cutoff 75%) against Academic Score % (Pass Mark 40%). Points colored by risk category.
            </p>
            <div style="height: 420px;">
                <canvas id="scatterChart"></canvas>
            </div>
        </div>
    </div>

    <script>
        let allStudents = [];
        let gradeChart = null;
        let riskDonutChart = null;
        let deptBarChart = null;
        let scatterChart = null;

        // Drill-down navigation state
        let drillLevel = 'dept'; // 'dept', 'section', 'student'
        let currentDept = null;
        let currentSection = null;

        // Fetch master dataset
        fetch('/api/data')
            .then(res => res.json())
            .then(data => {
                allStudents = data;
                populateSlicers(data);
                applyGlobalFilters();
            });

        function populateSlicers(data) {
            // Departments
            const depts = [...new Set(data.map(d => d.Department))].sort();
            const deptSelect = document.getElementById('deptSlicer');
            deptSelect.innerHTML = '<option value="ALL">All Departments</option>';
            depts.forEach(d => {
                const opt = document.createElement('option');
                opt.value = d;
                opt.textContent = d;
                deptSelect.appendChild(opt);
            });

            // Semesters
            const sems = [...new Set(data.map(d => d.Semester))].sort();
            const semSelect = document.getElementById('semSlicer');
            semSelect.innerHTML = '<option value="ALL">All Semesters</option>';
            sems.forEach(s => {
                const opt = document.createElement('option');
                opt.value = s;
                opt.textContent = s;
                if (s === 'Semester 3') opt.selected = true;
                semSelect.appendChild(opt);
            });
        }

        function switchTab(tabId) {
            document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            const targetBtn = (typeof event !== 'undefined' && event && event.target && event.target.classList) 
                ? event.target 
                : Array.from(document.querySelectorAll('.tab-btn')).find(b => b.getAttribute('onclick') && b.getAttribute('onclick').includes(tabId));
            if (targetBtn) targetBtn.classList.add('active');
            
            const targetTab = document.getElementById('tab-' + tabId);
            if (targetTab) targetTab.classList.add('active');

            const filtered = getFilteredData();
            if (tabId === 'overview') updateOverviewCharts(filtered);
            if (tabId === 'drilldown') renderDrilldown(filtered);
            if (tabId === 'toppers') renderToppers(filtered);
            if (tabId === 'lowattendance') renderLowAttendance(filtered);
            if (tabId === 'scatter') updateScatterChart(filtered);
        }

        function getFilteredData() {
            const dept = document.getElementById('deptSlicer').value;
            const sem = document.getElementById('semSlicer').value;
            const sec = document.getElementById('secSlicer').value;
            const risk = document.getElementById('riskSlicer').value;
            const search = document.getElementById('searchBox').value.toLowerCase().trim();

            return allStudents.filter(d => {
                const matchDept = (dept === 'ALL' || d.Department === dept);
                const matchSem = (sem === 'ALL' || d.Semester === sem);
                const matchSec = (sec === 'ALL' || d.Section === sec);
                const matchRisk = (risk === 'ALL' || d.RiskCategory === risk);
                const matchSearch = (search === '' || 
                    d.StudentName.toLowerCase().includes(search) || 
                    d.StudentID.toLowerCase().includes(search));
                return matchDept && matchSem && matchSec && matchRisk && matchSearch;
            });
        }

        function applyGlobalFilters() {
            const filtered = getFilteredData();
            updateKPIRibbon(filtered);
            updateOverviewCharts(filtered);
            renderDrilldown(filtered);
            renderToppers(filtered);
            renderLowAttendance(filtered);
            updateScatterChart(filtered);
        }

        function updateKPIRibbon(data) {
            const total = data.length;
            const passed = data.filter(d => d.ResultStatus === 'Passed').length;
            const passRate = total > 0 ? ((passed / total) * 100).toFixed(1) : '0.0';
            const avgScore = total > 0 ? (data.reduce((a, b) => a + Number(b.OverallPercentage), 0) / total).toFixed(1) : '0.0';
            const avgGpa = total > 0 ? (data.reduce((a, b) => a + Number(b.GPA), 0) / total).toFixed(2) : '0.00';
            const avgAtt = total > 0 ? (data.reduce((a, b) => a + Number(b.AttendancePercentage), 0) / total).toFixed(1) : '0.0';
            const eligible = data.filter(d => Number(d.AttendancePercentage) >= 75.0).length;
            const eligiblePct = total > 0 ? ((eligible / total) * 100).toFixed(1) : '0.0';
            const shortAtt = total - eligible;
            const atRisk = data.filter(d => d.RiskCategory !== 'Safe / Good Standing').length;
            const critRisk = data.filter(d => d.RiskCategory === 'Critical Risk (Acad + Att)').length;

            document.getElementById('kpi-total').textContent = total;
            document.getElementById('kpi-sub-enrolled').textContent = `${total} Students in Scope`;
            document.getElementById('kpi-pass-rate').textContent = passRate + '%';
            document.getElementById('kpi-passed-count').textContent = `${passed} of ${total} Passed`;
            document.getElementById('kpi-avg-score').textContent = avgScore + '%';
            document.getElementById('kpi-avg-gpa').textContent = `Class Avg GPA: ${avgGpa}`;
            document.getElementById('kpi-avg-att').textContent = avgAtt + '%';
            document.getElementById('kpi-exam-eligible').textContent = `${eligible} Eligible (≥75%)`;
            document.getElementById('kpi-eligible-pct').textContent = eligiblePct + '%';
            document.getElementById('kpi-short-att-count').textContent = `${shortAtt} Short Attendance`;
            document.getElementById('kpi-risk-count').textContent = atRisk;
            document.getElementById('kpi-crit-count').textContent = `${critRisk} Critical Tier`;
        }

        function updateOverviewCharts(data) {
            // 1. Grade Scale
            const gradesOrder = ['A+', 'A', 'B+', 'B', 'C', 'D', 'F'];
            const gradeCounts = gradesOrder.map(g => data.filter(d => d.OverallGrade === g).length);

            if (gradeChart) gradeChart.destroy();
            const gradeCtx = document.getElementById('gradeChart');
            if (gradeCtx) {
                gradeChart = new Chart(gradeCtx, {
                    type: 'bar',
                    data: {
                        labels: gradesOrder,
                        datasets: [{
                            label: 'Students Count',
                            data: gradeCounts,
                            backgroundColor: ['#10b981', '#3b82f6', '#60a5fa', '#93c5fd', '#fcd34d', '#f59e0b', '#ef4444'],
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } }
                    }
                });
            }

            // 2. Risk Donut
            const riskLabels = ['Safe / Good Standing', 'Attendance Risk', 'Academic Risk', 'Critical Risk (Acad + Att)'];
            const riskCounts = riskLabels.map(r => data.filter(d => d.RiskCategory === r).length);

            if (riskDonutChart) riskDonutChart.destroy();
            const riskCtx = document.getElementById('riskDonutChart');
            if (riskCtx) {
                riskDonutChart = new Chart(riskCtx, {
                    type: 'doughnut',
                    data: {
                        labels: riskLabels,
                        datasets: [{
                            data: riskCounts,
                            backgroundColor: ['#10b981', '#3b82f6', '#f59e0b', '#ef4444']
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: 'right' } }
                    }
                });
            }

            // 3. Department Comparison Bar
            const depts = [...new Set(data.map(d => d.Department))];
            const deptPassRates = depts.map(dept => {
                const dData = data.filter(d => d.Department === dept);
                const p = dData.filter(d => d.ResultStatus === 'Passed').length;
                return dData.length > 0 ? Number(((p / dData.length) * 100).toFixed(1)) : 0;
            });
            const deptAvgScores = depts.map(dept => {
                const dData = data.filter(d => d.Department === dept);
                return dData.length > 0 ? Number((dData.reduce((a, b) => a + Number(b.OverallPercentage), 0) / dData.length).toFixed(1)) : 0;
            });

            if (deptBarChart) deptBarChart.destroy();
            const deptCtx = document.getElementById('deptBarChart');
            if (deptCtx) {
                deptBarChart = new Chart(deptCtx, {
                    type: 'bar',
                    data: {
                        labels: depts,
                        datasets: [
                            {
                                label: 'Pass Rate (%)',
                                data: deptPassRates,
                                backgroundColor: '#10b981',
                                borderRadius: 6
                            },
                            {
                                label: 'Average Score (%)',
                                data: deptAvgScores,
                                backgroundColor: '#3b82f6',
                                borderRadius: 6
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: { y: { beginAtZero: true, max: 100 } }
                    }
                });
            }
        }

        // Drill-Down View Renderer
        function renderDrilldown(data) {
            const thead = document.getElementById('drilldownHeader');
            const tbody = document.getElementById('drilldownBody');
            const breadcrumb = document.getElementById('breadcrumbNav');
            const status = document.getElementById('drilldownStatus');

            if (drillLevel === 'dept') {
                breadcrumb.innerHTML = '<strong>Drilldown:</strong> <span>All Departments</span> (Click a row to drill down)';
                thead.innerHTML = `
                    <tr>
                        <th>Department Name</th>
                        <th>Total Students</th>
                        <th>Pass Rate %</th>
                        <th>Avg Score %</th>
                        <th>Avg GPA</th>
                        <th>Avg Attendance %</th>
                        <th>Exam-Eligible %</th>
                        <th>Critical Risk Count</th>
                        <th>Action</th>
                    </tr>
                `;
                tbody.innerHTML = '';
                const depts = [...new Set(data.map(d => d.Department))].sort();
                depts.forEach(dept => {
                    const dData = data.filter(d => d.Department === dept);
                    const total = dData.length;
                    const passed = dData.filter(d => d.ResultStatus === 'Passed').length;
                    const passRate = ((passed / total) * 100).toFixed(1);
                    const avgScore = (dData.reduce((a, b) => a + Number(b.OverallPercentage), 0) / total).toFixed(1);
                    const avgGpa = (dData.reduce((a, b) => a + Number(b.GPA), 0) / total).toFixed(2);
                    const avgAtt = (dData.reduce((a, b) => a + Number(b.AttendancePercentage), 0) / total).toFixed(1);
                    const eligible = ((dData.filter(d => Number(d.AttendancePercentage) >= 75).length / total) * 100).toFixed(1);
                    const critCount = dData.filter(d => d.RiskCategory === 'Critical Risk (Acad + Att)').length;

                    const tr = document.createElement('tr');
                    tr.style.cursor = 'pointer';
                    tr.onclick = () => drillToSection(dept);
                    tr.innerHTML = `
                        <td><strong>${dept}</strong></td>
                        <td>${total}</td>
                        <td><span class="badge ${passRate >= 80 ? 'badge-pass' : 'badge-fail'}">${passRate}%</span></td>
                        <td>${avgScore}%</td>
                        <td>${avgGpa}</td>
                        <td>${avgAtt}%</td>
                        <td>${eligible}%</td>
                        <td><span class="badge ${critCount > 0 ? 'badge-crit' : 'badge-safe'}">${critCount}</span></td>
                        <td><button class="badge badge-att" style="border:none; cursor:pointer;" onclick="event.stopPropagation(); drillToSection('${dept}');">Drill into Sections &rarr;</button></td>
                    `;
                    tbody.appendChild(tr);
                });
            } else if (drillLevel === 'section') {
                breadcrumb.innerHTML = `<strong>Drilldown:</strong> <span onclick="resetDrilldown()">All Departments</span> &rarr; <span>${currentDept}</span> (Click section to drill into students)`;
                thead.innerHTML = `
                    <tr>
                        <th>Department</th>
                        <th>Class Section</th>
                        <th>Total Students</th>
                        <th>Pass Rate %</th>
                        <th>Avg Score %</th>
                        <th>Avg GPA</th>
                        <th>Avg Attendance %</th>
                        <th>Action</th>
                    </tr>
                `;
                tbody.innerHTML = '';
                const dData = data.filter(d => d.Department === currentDept);
                const sections = ['A', 'B'];
                sections.forEach(sec => {
                    const sData = dData.filter(d => d.Section === sec);
                    const total = sData.length;
                    if (total === 0) return;
                    const passed = sData.filter(d => d.ResultStatus === 'Passed').length;
                    const passRate = ((passed / total) * 100).toFixed(1);
                    const avgScore = (sData.reduce((a, b) => a + Number(b.OverallPercentage), 0) / total).toFixed(1);
                    const avgGpa = (sData.reduce((a, b) => a + Number(b.GPA), 0) / total).toFixed(2);
                    const avgAtt = (sData.reduce((a, b) => a + Number(b.AttendancePercentage), 0) / total).toFixed(1);

                    const tr = document.createElement('tr');
                    tr.style.cursor = 'pointer';
                    tr.onclick = () => drillToStudents(currentDept, sec);
                    tr.innerHTML = `
                        <td>${currentDept}</td>
                        <td><strong>Section ${sec}</strong></td>
                        <td>${total}</td>
                        <td><span class="badge ${passRate >= 80 ? 'badge-pass' : 'badge-fail'}">${passRate}%</span></td>
                        <td>${avgScore}%</td>
                        <td>${avgGpa}</td>
                        <td>${avgAtt}%</td>
                        <td><button class="badge badge-att" style="border:none; cursor:pointer;" onclick="event.stopPropagation(); drillToStudents('${currentDept}', '${sec}');">View Students &rarr;</button></td>
                    `;
                    tbody.appendChild(tr);
                });
            } else if (drillLevel === 'student') {
                breadcrumb.innerHTML = `<strong>Drilldown:</strong> <span onclick="resetDrilldown()">All Departments</span> &rarr; <span onclick="drillToSection('${currentDept}')">${currentDept}</span> &rarr; <span>Section ${currentSection} Students</span>`;
                thead.innerHTML = `
                    <tr>
                        <th>Rank</th>
                        <th>Student ID</th>
                        <th>Name</th>
                        <th>Gender</th>
                        <th>Attendance %</th>
                        <th>Overall %</th>
                        <th>GPA</th>
                        <th>Grade</th>
                        <th>Status</th>
                        <th>Risk Tier</th>
                    </tr>
                `;
                tbody.innerHTML = '';
                const sData = data.filter(d => d.Department === currentDept && d.Section === currentSection).sort((a,b) => a.Rank - b.Rank);
                sData.forEach(d => {
                    const tr = document.createElement('tr');
                    let riskBadge = 'badge-safe';
                    if (d.RiskCategory.includes('Attendance Risk')) riskBadge = 'badge-att';
                    else if (d.RiskCategory.includes('Academic Risk')) riskBadge = 'badge-acad';
                    else if (d.RiskCategory.includes('Critical')) riskBadge = 'badge-crit';

                    tr.innerHTML = `
                        <td><strong>#${d.Rank}</strong></td>
                        <td><strong>${d.StudentID}</strong></td>
                        <td>${d.StudentName}</td>
                        <td>${d.Gender}</td>
                        <td>${d.AttendancePercentage}%</td>
                        <td>${d.OverallPercentage}%</td>
                        <td>${d.GPA}</td>
                        <td><strong>${d.OverallGrade}</strong></td>
                        <td><span class="badge ${d.ResultStatus === 'Passed' ? 'badge-pass' : 'badge-fail'}">${d.ResultStatus}</span></td>
                        <td><span class="badge ${riskBadge}">${d.RiskCategory}</span></td>
                    `;
                    tbody.appendChild(tr);
                });
            }
        }

        function drillToSection(dept) {
            drillLevel = 'section';
            currentDept = dept;
            renderDrilldown(getFilteredData());
        }

        function drillToStudents(dept, sec) {
            drillLevel = 'student';
            currentDept = dept;
            currentSection = sec;
            renderDrilldown(getFilteredData());
        }

        function resetDrilldown() {
            drillLevel = 'dept';
            currentDept = null;
            currentSection = null;
            renderDrilldown(getFilteredData());
        }

        // Toppers View Renderer
        function renderToppers(data) {
            const grid = document.getElementById('toppersGrid');
            grid.innerHTML = '';

            const depts = [...new Set(allStudents.map(d => d.Department))].sort();
            depts.forEach(dept => {
                const dData = allStudents.filter(d => d.Department === dept);
                const maxPct = Math.max(...dData.map(d => Number(d.OverallPercentage)));
                const deptToppers = dData.filter(d => Number(d.OverallPercentage) === maxPct);

                deptToppers.forEach(t => {
                    const card = document.createElement('div');
                    card.className = 'topper-card';
                    card.innerHTML = `
                        <div class="topper-badge">Rank 1 ${deptToppers.length > 1 ? '(Tie)' : ''}</div>
                        <div class="topper-dept">${dept} &middot; Sec ${t.Section}</div>
                        <div class="topper-name">${t.StudentName}</div>
                        <div style="font-size:12px; color:var(--text-muted);">ID: <strong>${t.StudentID}</strong></div>
                        <div class="topper-stat">
                            Overall Score: <strong>${t.OverallPercentage}%</strong> (${t.OverallGrade})<br>
                            Cumulative GPA: <strong>${t.GPA}</strong> | Attendance: <strong>${t.AttendancePercentage}%</strong>
                        </div>
                    `;
                    grid.appendChild(card);
                });
            });

            // Merit Leaderboard
            const tbody = document.getElementById('toppersTableBody');
            tbody.innerHTML = '';
            const top20 = [...data].sort((a,b) => a.Rank - b.Rank).slice(0, 20);
            top20.forEach(d => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><span class="badge badge-rank">#${d.Rank}</span></td>
                    <td>#${d.DenseRank}</td>
                    <td><strong>${d.StudentID}</strong></td>
                    <td>${d.StudentName}</td>
                    <td>${d.Department}</td>
                    <td>${d.Section}</td>
                    <td><strong>${d.OverallPercentage}%</strong></td>
                    <td>${d.GPA}</td>
                    <td><strong>${d.OverallGrade}</strong></td>
                    <td>${d.AttendancePercentage}%</td>
                    <td><span class="badge ${d.ResultStatus === 'Passed' ? 'badge-pass' : 'badge-fail'}">${d.ResultStatus}</span></td>
                `;
                tbody.appendChild(tr);
            });
        }

        // Low Attendance Registry
        function renderLowAttendance(data) {
            const tbody = document.getElementById('lowAttTableBody');
            const badge = document.getElementById('lowAttCountBadge');
            tbody.innerHTML = '';

            const lowAttStudents = data.filter(d => Number(d.AttendancePercentage) < 75.0)
                                       .sort((a,b) => Number(a.AttendancePercentage) - Number(b.AttendancePercentage));

            badge.textContent = `${lowAttStudents.length} Students Short Attendance (<75%)`;

            lowAttStudents.forEach(d => {
                const tr = document.createElement('tr');
                let riskBadge = 'badge-att';
                if (d.RiskCategory.includes('Critical')) riskBadge = 'badge-crit';

                const adminAction = Number(d.AttendancePercentage) < 65.0 
                    ? '<span class="badge badge-crit">Detained / Critical</span>'
                    : '<span class="badge badge-acad">Condonation Warning</span>';

                tr.innerHTML = `
                    <td><strong>${d.StudentID}</strong></td>
                    <td>${d.StudentName}</td>
                    <td>${d.Department}</td>
                    <td>Sec ${d.Section}</td>
                    <td>${d.ClassesAttended}</td>
                    <td>${d.TotalClasses}</td>
                    <td><strong style="color:var(--danger);">${d.AttendancePercentage}%</strong></td>
                    <td>${d.OverallPercentage}%</td>
                    <td><strong>${d.GPA}</strong></td>
                    <td><span class="badge ${d.ResultStatus === 'Passed' ? 'badge-pass' : 'badge-fail'}">${d.ResultStatus}</span></td>
                    <td><span class="badge ${riskBadge}">${d.RiskCategory}</span></td>
                    <td>${adminAction}</td>
                `;
                tbody.appendChild(tr);
            });
        }

        // Scatter Chart & 2x2 Risk Matrix
        function updateScatterChart(data) {
            const total = data.length;

            // 1. Update 2x2 Risk Matrix Grid Cards
            const acadData = data.filter(d => d.RiskCategory === 'Academic Risk');
            const safeData = data.filter(d => d.RiskCategory === 'Safe / Good Standing');
            const critData = data.filter(d => d.RiskCategory === 'Critical Risk (Acad + Att)');
            const attData  = data.filter(d => d.RiskCategory === 'Attendance Risk');

            function getQuadrantStats(arr) {
                if (arr.length === 0) return { score: '0.0', gpa: '0.00', att: '0.0' };
                const score = (arr.reduce((a, b) => a + Number(b.OverallPercentage), 0) / arr.length).toFixed(1);
                const gpa   = (arr.reduce((a, b) => a + Number(b.GPA), 0) / arr.length).toFixed(2);
                const att   = (arr.reduce((a, b) => a + Number(b.AttendancePercentage), 0) / arr.length).toFixed(1);
                return { score, gpa, att };
            }

            const acadStats = getQuadrantStats(acadData);
            const safeStats = getQuadrantStats(safeData);
            const critStats = getQuadrantStats(critData);
            const attStats  = getQuadrantStats(attData);

            const qAcadCount = document.getElementById('quad-acad-count');
            if (qAcadCount) {
                qAcadCount.textContent = acadData.length;
                document.getElementById('quad-acad-pct').textContent = total > 0 ? `(${((acadData.length / total) * 100).toFixed(1)}%)` : '(0.0%)';
                document.getElementById('quad-acad-stats').textContent = `Avg Score: ${acadStats.score}% · Avg GPA: ${acadStats.gpa} · Avg Att: ${acadStats.att}%`;

                document.getElementById('quad-safe-count').textContent = safeData.length;
                document.getElementById('quad-safe-pct').textContent = total > 0 ? `(${((safeData.length / total) * 100).toFixed(1)}%)` : '(0.0%)';
                document.getElementById('quad-safe-stats').textContent = `Avg Score: ${safeStats.score}% · Avg GPA: ${safeStats.gpa} · Avg Att: ${safeStats.att}%`;

                document.getElementById('quad-crit-count').textContent = critData.length;
                document.getElementById('quad-crit-pct').textContent = total > 0 ? `(${((critData.length / total) * 100).toFixed(1)}%)` : '(0.0%)';
                document.getElementById('quad-crit-stats').textContent = `Avg Score: ${critStats.score}% · Avg GPA: ${critStats.gpa} · Avg Att: ${critStats.att}%`;

                document.getElementById('quad-att-count').textContent = attData.length;
                document.getElementById('quad-att-pct').textContent = total > 0 ? `(${((attData.length / total) * 100).toFixed(1)}%)` : '(0.0%)';
                document.getElementById('quad-att-stats').textContent = `Avg Score: ${attStats.score}% · Avg GPA: ${attStats.gpa} · Avg Att: ${attStats.att}%`;
            }

            // 2. Prepare Scatter Points
            const scatterPoints = data.map(d => ({
                x: Number(d.AttendancePercentage),
                y: Number(d.OverallPercentage),
                student: d.StudentName,
                id: d.StudentID,
                dept: d.Department,
                gpa: d.GPA,
                risk: d.RiskCategory
            }));

            if (scatterChart) scatterChart.destroy();
            const ctx = document.getElementById('scatterChart');
            if (ctx) {
                scatterChart = new Chart(ctx, {
                    type: 'scatter',
                    data: {
                        datasets: [
                            {
                                label: 'Safe / Good Standing',
                                data: scatterPoints.filter(p => p.risk === 'Safe / Good Standing'),
                                backgroundColor: '#10b981',
                                pointRadius: 5
                            },
                            {
                                label: 'Attendance Risk',
                                data: scatterPoints.filter(p => p.risk === 'Attendance Risk'),
                                backgroundColor: '#3b82f6',
                                pointRadius: 5
                            },
                            {
                                label: 'Academic Risk',
                                data: scatterPoints.filter(p => p.risk === 'Academic Risk'),
                                backgroundColor: '#f59e0b',
                                pointRadius: 5
                            },
                            {
                                label: 'Critical Risk',
                                data: scatterPoints.filter(p => p.risk === 'Critical Risk (Acad + Att)'),
                                backgroundColor: '#ef4444',
                                pointRadius: 6
                            }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            x: {
                                title: { display: true, text: 'Class Attendance Percentage (%) - [Mandatory Cutoff: 75%]' },
                                min: 20, max: 100
                            },
                            y: {
                                title: { display: true, text: 'Overall Examination Score (%) - [Pass Mark: 40%]' },
                                min: 20, max: 100
                            }
                        },
                        plugins: {
                            tooltip: {
                                callbacks: {
                                    label: function(ctx) {
                                        const p = ctx.raw;
                                        return `${p.student} (${p.id}, ${p.dept}): Att ${p.x}%, Score ${p.y}%, GPA ${p.gpa} [${p.risk}]`;
                                    }
                                }
                            }
                        }
                    }
                });
            }
        }
    </script>
</body>
</html>
"""

class DashboardHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path in ['/', '/index.html']:
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode('utf-8'))
        elif self.path == '/api/data':
            if os.path.exists(SUMMARY_PATH):
                df = pd.read_csv(SUMMARY_PATH)
                data = df.to_dict(orient='records')
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode('utf-8'))
            else:
                self.send_response(404)
                self.end_headers()
        elif self.path == '/api/low_attendance':
            if os.path.exists(LOW_ATT_PATH):
                df = pd.read_csv(LOW_ATT_PATH)
                data = df.to_dict(orient='records')
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode('utf-8'))
            else:
                self.send_response(404)
                self.end_headers()
        elif self.path == '/api/detailed':
            if os.path.exists(DETAILED_PATH):
                df = pd.read_csv(DETAILED_PATH)
                data = df.to_dict(orient='records')
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode('utf-8'))
            else:
                self.send_response(404)
                self.end_headers()
        else:
            super().do_GET()

def start_server(port=8050):
    server_address = ('', port)
    httpd = HTTPServer(server_address, DashboardHandler)
    print(f"\n=======================================================")
    print(f" Live GradeSight Dashboard running at: http://localhost:{port}")
    print(f"=======================================================\n")
    httpd.serve_forever()

if __name__ == "__main__":
    start_server()
