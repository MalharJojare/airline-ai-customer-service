pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds() }
  environment {
    COMPOSE_PROJECT_NAME = 'airline-ai'
  }
  stages {
    stage('Checkout') {
      steps { checkout scm }
    }
    stage('Backend tests') {
      steps {
        sh 'docker-compose up -d db'
        sh 'docker-compose build backend'
        sh 'docker-compose run --rm backend pytest -q'
      }
    }
    stage('Frontend lint and build') {
      steps {
        sh 'docker-compose --profile tools build frontend-build'
        sh 'docker-compose --profile tools run --rm frontend-build'
      }
    }
    stage('Build application images') {
      steps { sh 'docker-compose build frontend backend' }
    }
    stage('Deploy (optional)') {
      when { expression { return env.DEPLOY_ENABLED == 'true' } }
      steps {
        sh 'docker-compose up -d'
      }
    }
  }
  post {
    always { sh 'docker-compose down --remove-orphans || true' }
    success { echo 'CI pipeline completed successfully.' }
    failure { echo 'Pipeline failed. Review the stage logs.' }
  }
}
