pipeline {
    agent any

    environment {
        IMAGE     = "khalissadakdaki/secure-notes"
        TAG       = "${BUILD_NUMBER}"
        CONTAINER = "secure-notes-app"
        PORT      = "5001"
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/khalissadakdaki/secure-notes.git'
            }
        }

        stage('Secrets Gitleaks') {
            steps {
                bat 'docker run --rm -v "%WORKSPACE%:/repo" zricethezav/gitleaks:latest detect --source=/repo --no-git --config=/repo/.gitleaks.toml --verbose'
            }
        }

        stage('Install dependencies') {
            steps {
                bat 'python -m venv venv'
                bat 'venv\\Scripts\\pip install -r requirements.txt'
                bat 'venv\\Scripts\\pip install bandit==1.7.10 pip-audit==2.7.3'
            }
        }

        stage('SAST Bandit') {
            steps {
                bat 'venv\\Scripts\\bandit -r app.py -ll'
            }
        }

        stage('Audit dependances') {
            steps {
                bat 'venv\\Scripts\\pip-audit -r requirements.txt'
            }
        }

        stage('Unit tests') {
            steps {
                bat 'venv\\Scripts\\python -m pytest -v'
            }
        }

        stage('Build Docker image') {
            steps {
                bat 'docker build --build-arg BUILD_NUMBER=%TAG% -t %IMAGE%:%TAG% -t %IMAGE%:latest .'
            }
        }

        stage('Scan image Trivy') {
            steps {
                bat 'docker save %IMAGE%:%TAG% -o image.tar'
                bat 'docker run --rm -v "%WORKSPACE%:/work" -v trivy-cache:/root/.cache/ aquasec/trivy:latest image --input /work/image.tar --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 --skip-db-update --ignorefile /work/.trivyignore'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials',
                                 usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    bat 'echo %DH_PASS%| docker login -u %DH_USER% --password-stdin'
                    retry(5) {
                        bat 'docker push %IMAGE%:%TAG%'
                    }
                    retry(5) {
                        bat 'docker push %IMAGE%:latest'
                    }
                }
            }
        }

        stage('Pull from Docker Hub') {
            steps {
                bat 'docker pull %IMAGE%:%TAG%'
            }
        }

        stage('Deploy') {
            steps {
                bat 'docker rm -f %CONTAINER% 2>nul || exit 0'
                bat 'docker run -d --name %CONTAINER% -p %PORT%:5000 %IMAGE%:%TAG%'
            }
        }

        stage('Verify') {
            steps {
                bat 'ping -n 12 127.0.0.1 >nul'
                bat 'curl -f http://localhost:%PORT%/health'
                bat 'curl -f http://localhost:%PORT%/api/info'
            }
        }

        stage('DAST OWASP ZAP') {
            steps {
                catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
                    bat 'docker run --rm -v "%WORKSPACE%:/zap/wrk:rw" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://host.docker.internal:%PORT% -r zap-report.html -I'
                }
                archiveArtifacts artifacts: 'zap-report.html', allowEmptyArchive: true
            }
        }
    }

    post {
        always  {
            bat 'if exist image.tar del image.tar'
            bat 'docker logout'
        }
        success { echo 'Pipeline DevSecOps réussi : http://localhost:5001' }
        failure { echo 'Pipeline bloqué par une étape de sécurité ou de build : voir les logs' }
    }
}
