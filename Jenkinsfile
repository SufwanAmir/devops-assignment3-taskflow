pipeline {
    agent any

    options {
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        TEST_REPO      = 'https://github.com/SufwanAmir/devops-assignment3-tests.git'
        TEST_IMAGE     = 'taskflow-selenium-tests:latest'
        TEST_CONTAINER = "taskflow-tests-${BUILD_NUMBER}"
        APP_URL        = 'http://app:5000'          // URL inside the Docker network
        PUBLIC_APP_URL = 'http://13.60.111.25:8081' // URL for people outside EC2
    }

    stages {
        stage('Checkout Application') {
            steps {
                checkout scm
                script {
                    // Recipient = author of the commit that triggered this build (never hard-coded)
                    env.COMMIT_AUTHOR_EMAIL = sh(script: 'git log -1 --format=%ae', returnStdout: true).trim()
                    env.COMMIT_AUTHOR_NAME  = sh(script: 'git log -1 --format=%an', returnStdout: true).trim()
                    env.COMMIT_SUBJECT      = sh(script: 'git log -1 --format=%s',  returnStdout: true).trim()
                    env.COMMIT_SHA          = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    echo "Triggered by commit ${env.COMMIT_SHA} from ${env.COMMIT_AUTHOR_NAME} <${env.COMMIT_AUTHOR_EMAIL}>"
                }
            }
        }

        stage('Build and Deploy Application') {
            steps {
                sh '''#!/bin/bash
                    set -euxo pipefail
                    docker compose down --remove-orphans || true
                    docker compose up --build -d --wait --wait-timeout 240
                    docker compose ps
                    curl --fail --silent --show-error http://localhost:8081/health
                '''
            }
        }

        stage('Checkout Tests') {
            steps {
                dir('selenium-tests') {
                    git branch: 'main', url: "${TEST_REPO}"
                }
            }
        }

        stage('Containerized Selenium Tests') {
            steps {
                dir('selenium-tests') {
                    sh '''#!/bin/bash
                        set -euxo pipefail
                        rm -rf reports && mkdir -p reports
                        docker build -t "$TEST_IMAGE" .
                        docker rm -f "$TEST_CONTAINER" 2>/dev/null || true
                        set +e
                        docker run --name "$TEST_CONTAINER" --network devops-network --shm-size=1g \
                            -e BASE_URL="$APP_URL" "$TEST_IMAGE"
                        TEST_EXIT=$?
                        set -e
                        docker cp "$TEST_CONTAINER":/tests/reports/. reports/ || true
                        docker rm -f "$TEST_CONTAINER" || true
                        exit $TEST_EXIT
                    '''
                }
            }
            post {
                always {
                    script {
                        def r = junit testResults: 'selenium-tests/reports/*.xml', allowEmptyResults: true
                        env.TEST_SUMMARY = "Total: ${r.totalCount}, Passed: ${r.passCount}, Failed: ${r.failCount}, Skipped: ${r.skipCount}"
                    }
                    archiveArtifacts artifacts: 'selenium-tests/reports/*.xml', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            script {
                def recipient = env.COMMIT_AUTHOR_EMAIL ?: sh(script: 'git log -1 --format=%ae', returnStdout: true).trim()
                def summary = env.TEST_SUMMARY ?: 'Tests did not run (an earlier stage failed).'
                emailext(
                    to: recipient,
                    subject: "TaskFlow pipeline #${BUILD_NUMBER}: ${currentBuild.currentResult} - ${summary}",
                    mimeType: 'text/html',
                    attachmentsPattern: 'selenium-tests/reports/*.xml',
                    body: """
                        <h2>TaskFlow Selenium Test Results</h2>
                        <p>Hi ${env.COMMIT_AUTHOR_NAME ?: ''}, your push triggered Jenkins build <b>#${BUILD_NUMBER}</b>.</p>
                        <table border="1" cellpadding="6" cellspacing="0">
                          <tr><td><b>Result</b></td><td>${currentBuild.currentResult}</td></tr>
                          <tr><td><b>Selenium tests</b></td><td>${summary}</td></tr>
                          <tr><td><b>Commit</b></td><td>${env.COMMIT_SHA ?: ''} - ${env.COMMIT_SUBJECT ?: ''}</td></tr>
                          <tr><td><b>Application</b></td><td><a href="${PUBLIC_APP_URL}">${PUBLIC_APP_URL}</a></td></tr>
                          <tr><td><b>Test report</b></td><td><a href="${BUILD_URL}testReport/">${BUILD_URL}testReport/</a></td></tr>
                          <tr><td><b>Console log</b></td><td><a href="${BUILD_URL}console">${BUILD_URL}console</a></td></tr>
                        </table>
                        <p>The JUnit XML report is attached.</p>
                    """
                )
            }
        }
    }
}
