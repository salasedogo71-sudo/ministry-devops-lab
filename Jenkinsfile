pipeline {
    agent any
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timestamps()
    }
    environment {
        IMAGE_NAME = 'ministry-portal:ci'
        TRIVY_CACHE_DIR = '/var/lib/jenkins/.cache/trivy'
        SECURITY_THRESHOLD = 'HIGH,CRITICAL'
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'rm -rf security-reports && mkdir -p security-reports'
            }
        }
        stage('Code Validation') {
            steps {
                sh 'python3 -m py_compile portal/app.py'
                sh 'bash -n scripts/health-check.sh'
            }
        }
        stage('Automated Testing') {
            steps {
                sh 'python3 -m unittest discover -s tests -v'
            }
        }
        stage('Script Quality Check') {
            steps {
                sh 'shellcheck scripts/health-check.sh'
            }
        }
        stage('Source Security Scan') {
            steps {
                sh 'trivy fs --scanners secret --skip-dirs .git --skip-dirs security-reports --format table --exit-code 1 .'
                sh 'trivy config --skip-dirs .git --skip-dirs security-reports --format json --exit-code 0 --output security-reports/config.json .'
            }
        }
        stage('Docker Build') {
            steps {
                sh 'docker build -t "$IMAGE_NAME" .'
            }
        }
        stage('Image Vulnerability Scan') {
            steps {
                sh 'trivy image --image-src docker --scanners vuln --format json --exit-code 0 --output security-reports/vulnerabilities.json "$IMAGE_NAME"'
            }
        }
        stage('SBOM Generation') {
            steps {
                sh 'trivy image --image-src docker --format cyclonedx --output security-reports/sbom.cdx.json "$IMAGE_NAME"'
                sh 'jq empty security-reports/sbom.cdx.json'
            }
        }
        stage('Security Gate') {
            steps {
                sh 'echo "Security threshold: $SECURITY_THRESHOLD"'
                sh 'trivy image --image-src docker --scanners vuln --severity "$SECURITY_THRESHOLD" --format table --exit-code 1 "$IMAGE_NAME"'
            }
        }
    }
    post {
        always {
            archiveArtifacts(artifacts: 'security-reports/*.json', allowEmptyArchive: true, fingerprint: true)
            echo 'Pipeline execution completed.'
        }
        success {
            echo 'Build and security policy checks passed.'
        }
        failure {
            echo 'Pipeline failed. Review the failed stage.'
        }
    }
}
