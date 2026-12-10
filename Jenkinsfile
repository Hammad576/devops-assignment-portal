
pipeline {
    agent {
        label 'fa22-bcs-031-linux'
    }

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    environment {
        REPORT_RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out source code from GitHub...'
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                echo 'Checking Agent environment...'
                sh '''
                    echo "Python version:"
                    python3 --version

                    echo "Git version:"
                    git --version

                    echo "Current directory:"
                    pwd

                    echo "Workspace contents:"
                    ls -la
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Creating Python virtual environment...'
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                echo 'Running application tests...'

                catchError(
                    buildResult: 'FAILURE',
                    stageResult: 'FAILURE'
                ) {
                    sh '''
                        .venv/bin/python -m pytest \
                            -v \
                            --json-report \
                            --json-report-file=pytest-report.json
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                echo 'Generating JSON test report...'
                sh '''
                    .venv/bin/python receiver/generate_report.py
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                echo 'Archiving test reports...'

                archiveArtifacts(
                    artifacts: 'pytest-report.json,formatted-report.json',
                    fingerprint: true
                )
            }
        }

        stage('Send Report') {
            steps {
                echo 'Sending report to local Flask receiver...'

                sh '''
                    .venv/bin/python receiver/send_report.py
                '''
            }
        }
    }
}
