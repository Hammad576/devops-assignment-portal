
import json
import os
from datetime import datetime, timezone

INPUT_FILE = "pytest-report.json"
OUTPUT_FILE = "formatted-report.json"


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        pytest_report = json.load(file)

    tests = []

    for test in pytest_report.get("tests", []):
        result = test.get("outcome", "unknown")
        failure_message = None

        if result == "failed":
            for phase in ("call", "setup", "teardown"):
                phase_data = test.get(phase, {})
                crash = phase_data.get("crash", {})
                failure_message = (
                    crash.get("message")
                    or phase_data.get("longrepr")
                )
                if failure_message:
                    break

        tests.append({
            "name": test.get("nodeid", "unknown"),
            "result": result,
            "failure_message": failure_message
        })

    total = len(tests)
    passed = sum(t["result"] == "passed" for t in tests)
    failed = sum(t["result"] == "failed" for t in tests)
    skipped = sum(t["result"] == "skipped" for t in tests)

    report = {
        "repository": os.environ.get(
            "GIT_URL", "https://github.com/Hammad576/devops-assignment-portal"
        ),
        "branch": os.environ.get(
            "GIT_BRANCH", os.environ.get("BRANCH_NAME", "main")
        ),
        "commit_sha": os.environ.get("GIT_COMMIT", "unknown"),
        "job_name": os.environ.get("JOB_NAME", "local-test"),
        "build_number": os.environ.get("BUILD_NUMBER", "local-test-001"),
        "build_url": os.environ.get("BUILD_URL", ""),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tests": tests,
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "overall_status": "passed" if failed == 0 else "failed"
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"Report generated: {OUTPUT_FILE}")
    print(f"Total: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")
    print(f"Status: {report['overall_status']}")


if __name__ == "__main__":
    main()
