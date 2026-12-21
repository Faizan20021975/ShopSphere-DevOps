pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Build Backend Image') {
            steps {
                bat 'docker build -t shopsphere-backend:dev-ci -f server/Dockerfile server'
            }
        }

        stage('Backend Tests') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:dev-ci python manage.py test'
            }
        }

        stage('Django System Check') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:dev-ci python manage.py check'
            }
        }

        stage('Build Frontend Image') {
            steps {
                bat 'docker build -t shopsphere-frontend:dev-ci -f client/Dockerfile client'
            }
        }
    }

    post {
        success {
            echo 'Integrated Dev CI completed successfully!'
        }
        failure {
            echo 'Dev CI failed. Check the stage logs.'
        }
    }
}