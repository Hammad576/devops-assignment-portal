
# DevOps Assignment Submission Portal

A Flask-based assignment submission portal developed for the DevOps for Cloud Computing course at COMSATS University Islamabad, Attock Campus.

This project demonstrates Continuous Integration (CI) using Jenkins with a Docker-based Controller and Agent architecture. Jenkins automatically checks out source code, installs dependencies, executes tests, generates JSON reports, archives artifacts, and sends test reports to a local Flask receiver.

## Features

- Submit assignments with student name, registration number, assignment title, and submission URL.
- Validate submission information.
- Reject missing registration numbers and invalid URLs.
- Save and display valid submissions.
- Automated testing using pytest.
- Jenkins Controller and Agent architecture using Docker.
- Seven-stage Jenkins CI pipeline.
- Automatic builds using GitHub SCM polling.
- Generate structured JSON test reports.
- Archive test reports as Jenkins build artifacts.
- Deliver both successful and failed test reports to a local Flask receiver.

## Project Structure

```text
devops-assignment-portal/
├── app/
│   ├── app.py
│   └── templates/
│       └── index.html
├── tests/
│   └── test_app.py
├── receiver/
│   ├── receiver.py
│   ├── generate_report.py
│   └── send_report.py
├── jenkins-agent/
│   └── Dockerfile
├── Jenkinsfile
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.12 or compatible version
- Git
- Docker Engine
- Docker Compose (optional)
- Jenkins Controller image: `jenkins/jenkins:lts-jdk21`
- Jenkins Agent image: `jenkins/inbound-agent:alpine-jdk21`
- GitHub account

## Installation

Clone the repository:

```bash
git clone https://github.com/Hammad576/devops-assignment-portal.git
cd devops-assignment-portal
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows PowerShell, activate using:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

Start the Flask application:

```bash
python app/app.py
```

Open the application in your browser using the local address shown by Flask, normally:

```text
http://127.0.0.1:5000
```

## Run Automated Tests Locally

Execute:

```bash
python -m pytest -v
```

The test suite verifies:

1. A valid submission is saved successfully.
2. A missing registration number is rejected.
3. An invalid submission URL is rejected.

To generate a pytest JSON report:

```bash
python -m pytest -v --json-report --json-report-file=pytest-report.json
```

## Jenkins Architecture

The project uses separate Docker containers for the Jenkins Controller and Jenkins Agent.

| Component | Configuration |
|---|---|
| Controller container | `fa22-bcs-031-jenkins-controller` |
| Agent container | `fa22-bcs-031-jenkins-agent` |
| Jenkins Agent node | `fa22-bcs-031-linux` |
| Agent label | `fa22-bcs-031-linux` |
| Pipeline job | `fa22-bcs-031-assignment-pipeline` |
| Controller port | `8080` |
| Agent communication port | `50000` |
| Docker network | `fa22-bcs-031-jenkins-network` |

### Controller Configuration

- Runs in its own Docker container.
- Uses a persistent Jenkins home volume.
- Built-in node executors are configured to `0`.
- Coordinates pipeline execution and delegates builds to the Agent.
- Configured with CPU and memory resource limits.

### Agent Configuration

- Runs in a separate Docker container.
- Uses the custom image built from `jenkins-agent/Dockerfile`.
- Includes Python, pip, virtual environment support, and Git.
- Connected to the Controller using the inbound agent connection.
- Uses the label `fa22-bcs-031-linux`.
- Has one executor and a separate persistent workspace volume.
- Configured with CPU and memory resource limits.

### Agent Docker Image

Build the custom Agent image from the project root:

```bash
docker build -t fa22-bcs-031-jenkins-agent:python ./jenkins-agent
```

The Agent uses a separate workspace volume so that build files remain available across container restarts.

## Jenkins Pipeline

The pipeline definition is stored in the root-level `Jenkinsfile`.

All pipeline stages execute on the Agent using:

```groovy
agent {
    label 'fa22-bcs-031-linux'
}
```

The pipeline contains seven stages:

| Stage | Description |
|---|---|
| Checkout | Retrieves source code from GitHub. |
| Environment Check | Checks Python, Git, workspace, and execution environment. |
| Install Dependencies | Creates a virtual environment and installs requirements. |
| Test | Executes pytest and generates a JSON test report. |
| Generate Report | Creates a formatted JSON report with test results and build information. |
| Archive Artifacts | Archives pytest and formatted JSON reports. |
| Send Report | Sends the report to the local Flask receiver. |

### Automatic Build Trigger

The pipeline uses Jenkins SCM polling:

```groovy
triggers {
    pollSCM('H/5 * * * *')
}
```

Jenkins checks the GitHub repository approximately every five minutes and starts a new build when changes are detected.

### Configure the Jenkins Pipeline Job

Create a Pipeline job with the following configuration:

- Job name: `fa22-bcs-031-assignment-pipeline`
- Definition: Pipeline script from SCM
- SCM: Git
- Repository URL: `https://github.com/Hammad576/devops-assignment-portal`
- Branch: `*/main`
- Script path: `Jenkinsfile`

## Local Test Report Receiver

A local Flask application receives JSON test reports from the Jenkins Agent.

### Start the Receiver

Open a separate terminal in the project root:

```bash
python receiver/receiver.py
```

The receiver listens on port `5001` and binds to `0.0.0.0`.

Local receiver address:

```text
http://127.0.0.1:5001
```

### Agent-to-Host Communication

The Jenkins Agent sends reports to:

```text
http://host.docker.internal:5001/report
```

The Agent container is configured with the Docker host gateway mapping so it can communicate with the host machine.

Keep the Flask receiver running while Jenkins executes the pipeline.

### Report Files

The pipeline generates:

- `pytest-report.json` — Raw pytest execution report.
- `formatted-report.json` — Structured report containing test and build information.
- `test-report.json` — Report received and saved by the local Flask receiver.

The formatted report includes:

- Repository URL
- Branch name
- Commit SHA
- Jenkins job name
- Build number
- Build URL
- Timestamp
- Individual test results
- Failure messages
- Total, passed, failed, and skipped test counts
- Overall pipeline status

## Handling Failed Tests

The pipeline uses Jenkins `catchError` around the test stage.

This ensures that a test failure marks the build as failed while allowing the following stages to execute:

1. Generate Report
2. Archive Artifacts
3. Send Report

Therefore, failed test reports are also generated, archived, and delivered to the local receiver.

## CI Demonstration

The project demonstrates three important build scenarios:

### 1. Passing Build

- All application tests pass.
- A successful JSON report is generated.
- Artifacts are archived in Jenkins.
- The local receiver receives the report.

### 2. Failing Build

- An intentional defect is introduced into the application.
- At least one test fails.
- Jenkins marks the build as failed.
- The report is still generated and archived.
- The local receiver receives the failed report.

### 3. Corrected Build

- The intentional defect is fixed.
- Changes are pushed to GitHub.
- Jenkins detects the changes through SCM polling.
- All tests pass again.
- A new successful report is archived and delivered.

## Jenkins Queue and Resource Demonstration

The assignment also demonstrates:

- Stopping the Agent while keeping the Controller running.
- Triggering a build while the Agent is offline.
- Observing the build waiting in the Jenkins queue.
- Restarting the Agent.
- Confirming that the queued build executes after reconnection.
- Monitoring Controller and Agent resource usage with:

```bash
docker stats
```

## GitHub Repository

[https://github.com/Hammad576/devops-assignment-portal](https://github.com/Hammad576/devops-assignment-portal)

## GitHub Pages Preview

The repository includes a static preview website in `docs/index.html`.

GitHub Pages can host this static preview independently. The Jenkins CI pipeline described in this assignment focuses on testing, reporting, artifact archiving, and report delivery.

---

**Course:** DevOps for Cloud Computing
**University:** COMSATS University Islamabad, Attock Campus
**Registration Number:** FA22-BCS-031
