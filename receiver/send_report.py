
import json
import os
import urllib.request
import urllib.error

REPORT_FILE = "formatted-report.json"

RECEIVER_URL = os.environ.get(
    "REPORT_RECEIVER_URL",
    "http://host.docker.internal:5001/report"
)


def main():
    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    report_data = json.dumps(report).encode("utf-8")

    request = urllib.request.Request(
        RECEIVER_URL,
        data=report_data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response_data = response.read().decode("utf-8")

            print(f"HTTP Status: {response.status}")
            print(f"Receiver response: {response_data}")
            print(f"Report status: {report['overall_status']}")

    except urllib.error.URLError as error:
        print(f"Failed to send report: {error}")
        raise


if __name__ == "__main__":
    main()
