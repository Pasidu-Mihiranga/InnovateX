#!/usr/bin/env python3
"""
Automation script for judges
This script sets up the environment, starts services, and generates outputs
"""

import subprocess
import sys
import time
from pathlib import Path
import shutil

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "data"
EVIDENCE_DIR = PROJECT_ROOT / "evidence"
RESULTS_DIR = Path("./results")

def log(message):
    """Print log message"""
    print(f"[RUN_DEMO] {message}")

def install_dependencies():
    """Install required dependencies"""
    log("Installing dependencies...")
    
    requirements_file = PROJECT_ROOT / "requirements.txt"
    
    if not requirements_file.exists():
        log("ERROR: requirements.txt not found")
        return False
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            check=True,
            capture_output=True
        )
        log("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        log(f"ERROR: Failed to install dependencies: {e}")
        return False

def check_data_files():
    """Check if required data files exist"""
    log("Checking data files...")
    
    required_files = [
        DATA_DIR / "input" / "products_list.csv",
        DATA_DIR / "input" / "customer_data.csv"
    ]
    
    for file in required_files:
        if not file.exists():
            log(f"ERROR: Required file not found: {file}")
            return False
    
    log("All required data files found")
    return True

def start_streaming_server():
    """Start the streaming server in background"""
    log("Starting streaming server...")
    
    server_script = DATA_DIR / "streaming-server" / "stream_server.py"
    
    if not server_script.exists():
        log("ERROR: Streaming server script not found")
        return None
    
    try:
        process = subprocess.Popen(
            [sys.executable, str(server_script), "--port", "8765", "--speed", "50", "--loop"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=server_script.parent
        )
        
        # Wait for server to start
        time.sleep(3)
        
        if process.poll() is not None:
            log("ERROR: Streaming server failed to start")
            return None
        
        log("Streaming server started successfully")
        return process
    
    except Exception as e:
        log(f"ERROR: Failed to start streaming server: {e}")
        return None

def run_main_system(output_path: Path):
    """Run the main detection system"""
    log(f"Running main system, output to {output_path}...")
    
    main_script = SRC_DIR / "main.py"
    
    if not main_script.exists():
        log("ERROR: Main script not found")
        return False
    
    try:
        # Run for limited time (e.g., 60 seconds for demo)
        result = subprocess.run(
            [
                sys.executable,
                str(main_script),
                "--products", str(DATA_DIR / "input" / "products_list.csv"),
                "--customers", str(DATA_DIR / "input" / "customer_data.csv"),
                "--output", str(output_path),
                "--host", "127.0.0.1",
                "--port", "8765"
            ],
            timeout=60,
            capture_output=True,
            text=True
        )
        
        log("Main system execution completed")
        log(f"Output: {result.stdout}")
        
        if result.stderr:
            log(f"Errors: {result.stderr}")
        
        return True
    
    except subprocess.TimeoutExpired:
        log("System ran for 60 seconds (demo timeout)")
        return True
    except Exception as e:
        log(f"ERROR: Failed to run main system: {e}")
        return False

def run_dashboard():
    """Start the dashboard (optional, for demo)"""
    log("Starting dashboard...")
    
    dashboard_script = SRC_DIR / "dashboard" / "app.py"
    
    if not dashboard_script.exists():
        log("WARNING: Dashboard script not found, skipping")
        return None
    
    try:
        process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", str(dashboard_script), "--server.headless", "true"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        log("Dashboard started on http://localhost:8501")
        return process
    
    except Exception as e:
        log(f"WARNING: Failed to start dashboard: {e}")
        return None

def copy_results():
    """Copy results to ./results/ directory"""
    log("Copying results...")
    
    # Create results directory
    RESULTS_DIR.mkdir(exist_ok=True)
    
    # Copy test results
    test_output = EVIDENCE_DIR / "output" / "test" / "events.jsonl"
    if test_output.exists():
        shutil.copy(test_output, RESULTS_DIR / "test_events.jsonl")
        log(f"Copied test results: {RESULTS_DIR / 'test_events.jsonl'}")
    
    # Copy final results
    final_output = EVIDENCE_DIR / "output" / "final" / "events.jsonl"
    if final_output.exists():
        shutil.copy(final_output, RESULTS_DIR / "final_events.jsonl")
        log(f"Copied final results: {RESULTS_DIR / 'final_events.jsonl'}")
    
    # Copy database
    db_file = PROJECT_ROOT / "store_data.db"
    if db_file.exists():
        shutil.copy(db_file, RESULTS_DIR / "store_data.db")
        log(f"Copied database: {RESULTS_DIR / 'store_data.db'}")
    
    log("Results copied successfully")

def main():
    """Main execution"""
    
    log("="*60)
    log("PROJECT SENTINEL - AUTOMATED DEMO")
    log("="*60)
    
    # Step 1: Install dependencies
    if not install_dependencies():
        log("FAILED: Could not install dependencies")
        sys.exit(1)
    
    # Step 2: Check data files
    if not check_data_files():
        log("FAILED: Required data files missing")
        sys.exit(1)
    
    # Step 3: Start streaming server
    server_process = start_streaming_server()
    if not server_process:
        log("FAILED: Could not start streaming server")
        sys.exit(1)
    
    try:
        # Step 4: Run main system for test dataset
        test_output = EVIDENCE_DIR / "output" / "test" / "events.jsonl"
        if not run_main_system(test_output):
            log("WARNING: Test run had issues")
        
        # Step 5: Run main system for final dataset (if different data available)
        # For demo, we'll use the same run
        final_output = EVIDENCE_DIR / "output" / "final" / "events.jsonl"
        if not run_main_system(final_output):
            log("WARNING: Final run had issues")
        
        # Step 6: Copy results
        copy_results()
        
        # Step 7: Start dashboard (optional)
        dashboard_process = run_dashboard()
        
        if dashboard_process:
            log("="*60)
            log("DEMO COMPLETE")
            log("Dashboard running at http://localhost:8501")
            log("Results available in ./results/")
            log("Press Ctrl+C to stop all services")
            log("="*60)
            
            try:
                dashboard_process.wait()
            except KeyboardInterrupt:
                log("Stopping services...")
                dashboard_process.terminate()
        else:
            log("="*60)
            log("DEMO COMPLETE")
            log("Results available in ./results/")
            log("="*60)
    
    finally:
        # Cleanup
        if server_process:
            server_process.terminate()
            log("Streaming server stopped")
    
    log("All done!")

if __name__ == "__main__":
    main()