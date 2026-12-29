
pipeline {
    agent any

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
    }

    post {
        success {
            echo 'CI pipeline completed successfully. Application images are built.'
        }

        failure {
            echo 'Pipeline failed. Review the stage logs.'
        }
    }
}
