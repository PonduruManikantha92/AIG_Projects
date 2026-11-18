import json
import subprocess
import sys
from pathlib import Path
from Utilities.config import REPORT_DIR
from Utilities.send_mail import send_smoke_test_mail

project_dir = Path(__file__).resolve().parent
result_file = REPORT_DIR / "execution_results.json"

# Remove the previous run's results to prevent stale data
if result_file.exists():
    result_file.unlink()

result = subprocess.run(
    [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        "-s",
        "testCases/test_Mitr_Login_Page.py",
        "-m",
        "smoke",
        f"--html={REPORT_DIR / 'smoke_report.html'}",
        "--self-contained-html",
    ],
    cwd=project_dir
)

print("Pytest exit code:", result.returncode)
print("Results JSON exists:", result_file.exists())

if result_file.exists():
    with open(result_file, "r", encoding="utf-8") as file:
        execution_steps = json.load(file)
else:
    execution_steps = []

print("Execution steps loaded:", len(execution_steps))
print("Execution data:", execution_steps)

passed = sum(
    step.get("status", "").upper() == "PASSED"
    for step in execution_steps
)
failed = sum(
    step.get("status", "").upper() == "FAILED"
    for step in execution_steps
)

status = "PASSED" if result.returncode == 0 else "FAILED"

send_smoke_test_mail(
    status=status,
    passed=passed,
    failed=failed,
    execution_steps=execution_steps
)