"""
GradeSight: Automated Playwright Screenshot & Demo Video Generator
Starts the local dashboard server, captures high-definition full-page screenshots
of each analytical view, and records a demo walkthrough video.
"""

import os
import sys
import time
import shutil
import threading
from http.server import HTTPServer

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from dashboard_app import DashboardHandler

PORT = 8090

def run_server():
    server = HTTPServer(('127.0.0.1', PORT), DashboardHandler)
    server.serve_forever()

def main():
    os.makedirs("docs/screenshots", exist_ok=True)
    os.makedirs("docs/demo", exist_ok=True)
    
    # Start server in background thread
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(2)
    print(f"Local server running on http://127.0.0.1:{PORT}")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Create context with video recording enabled
        video_dir = os.path.abspath("docs/demo/temp_video")
        os.makedirs(video_dir, exist_ok=True)
        
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            record_video_dir=video_dir,
            record_video_size={"width": 1280, "height": 720}
        )
        
        page = context.new_page()
        page.goto(f"http://127.0.0.1:{PORT}", wait_until="networkidle")
        time.sleep(2) # Wait for Chart.js rendering
        
        print("1. Capturing Executive Overview...")
        page.screenshot(path="docs/screenshots/01_executive_overview.png", full_page=True)
        time.sleep(2)

        print("2. Capturing Pass Rate & Drill-down View...")
        page.click("button:has-text('2. Pass Rate & Department Drill-Down')")
        time.sleep(1.5)
        page.screenshot(path="docs/screenshots/02_drilldown_view.png", full_page=True)
        time.sleep(1.5)
        
        # Perform drill-down into Computer Science -> Section A
        print("   Drilling into Computer Science -> Section A...")
        page.click("button:has-text('Drill into Sections')")
        time.sleep(1.5)
        page.click("button:has-text('View Students')")
        time.sleep(1.5)
        page.screenshot(path="docs/screenshots/02b_drilldown_students.png", full_page=True)
        time.sleep(1)

        print("3. Capturing Academic Toppers & Merit Leaderboard (Tie Handling)...")
        page.click("button:has-text('3. Academic Toppers & Merit')")
        time.sleep(2)
        page.screenshot(path="docs/screenshots/03_toppers_view.png", full_page=True)
        time.sleep(2)

        print("4. Capturing Low-Attendance Action Registry...")
        page.click("button:has-text('4. Low-Attendance Action Registry')")
        time.sleep(2)
        page.screenshot(path="docs/screenshots/04_low_attendance_registry.png", full_page=True)
        time.sleep(2)

        print("5. Capturing Risk Matrix & Scatter Correlation...")
        page.click("button:has-text('5. Risk Quadrants & Correlation')")
        time.sleep(2)
        page.screenshot(path="docs/screenshots/05_risk_scatter.png", full_page=True)
        time.sleep(2)
        
        # Filter demonstration in demo video
        print("   Demonstrating department filter interaction...")
        page.select_option("#deptSlicer", "Information Technology")
        time.sleep(2)
        page.click("button:has-text('1. Executive Overview & KPIs')")
        time.sleep(3)

        # Close page and context to finalize video
        page.close()
        context.close()
        browser.close()
        print("Browser session closed.")

        # Find recorded video and rename to docs/demo/dashboard_demo.webm
        video_files = [f for f in os.listdir(video_dir) if f.endswith(('.webm', '.mp4'))]
        if video_files:
            src_video = os.path.join(video_dir, video_files[0])
            dest_video = "docs/demo/dashboard_demo.webm"
            shutil.move(src_video, dest_video)
            print(f" Recorded demo video saved to: {dest_video}")
            shutil.rmtree(video_dir, ignore_errors=True)
        else:
            print("No video file found in temporary directory.")

    print(" Screenshot and video capture completed successfully.")

if __name__ == "__main__":
    main()
