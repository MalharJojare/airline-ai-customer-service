
pipeline {
    agent any

    triggers {
        pollSCM('H/2 * * * *')
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        COMPOSE_PROJECT_NAME = 'airline-ai-customer-service'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Start Database') {
            steps {
                sh 'docker compose up -d db'
            }
        }

        stage('Backend Tests') {
            steps {
                sh 'docker compose build backend'
                sh 'docker compose run --rm backend sh -c "PYTHONPATH=. python -m pytest -q"'
            }
        }

        stage('Frontend Lint and Build') {
            steps {
                sh 'docker compose --profile tools build frontend-build'
                sh 'docker compose --profile tools run --rm frontend-build'
            }
        }

        stage('Build Application Images') {
            steps {
                sh 'docker compose build frontend backend'
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'openai-api-key',
                        variable: 'OPENAI_API_KEY'
                    )
                ]) {
                    sh 'docker compose up -d --no-deps backend frontend'
                }
            }
        }

        stage('Deployment Verification') {
            steps {
                sh '''
                    docker compose ps
                    docker compose exec -T backend python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/health').read().decode())"
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD pipeline completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Review the Console Output.'
        }
    }
}
