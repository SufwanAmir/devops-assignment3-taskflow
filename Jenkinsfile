pipeline {
    agent any
    environment {
        APP_IMAGE = 'taskflow-app:latest'
        TEST_REPO = 'https://github.com/SufwanAmir/devops-assignment3-tests.git'
        APP_URL = 'http://app:5000'
    }
    stages {
        stage('Checkout Application') {
            steps { checkout scm }
        }
        stage('Build and Deploy Application') {
            steps {
                sh '''#!/bin/bash
                    set -euxo pipefail
                    docker compose down --remove-orphans || true
                    docker compose up --build -d
                    for i in {1..30}; do
                      if curl --fail --silent http://localhost:8081/health; then exit 0; fi
                      sleep 2
                    done
                    docker compose logs
                    exit 1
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
                        docker build -t taskflow-selenium-tests:latest .
                        docker run --rm --network devops-network -e BASE_URL="$APP_URL" taskflow-selenium-tests:latest
                    '''
                }
            }
        }
    }
    post {
        always {
            script {
                def recipient = sh(script: 'git log -1 --format=%ae', returnStdout: true).trim()
                emailext(
                    to: recipient,
                    subject: "TaskFlow pipeline #${BUILD_NUMBER}: ${currentBuild.currentResult}",
                    mimeType: 'text/html',
                    body: """<p>Jenkins pipeline <b>#${BUILD_NUMBER}</b> finished with <b>${currentBuild.currentResult}</b>.</p><p>Application: http://13.60.111.25:8081</p><p>Build: ${BUILD_URL}</p>"""
                )
            }
        }
    }
}
