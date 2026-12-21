pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Build Backend Image') {
            steps {
                bat 'docker build -t shopsphere-backend:main-ci -f server/Dockerfile server'
            }
        }

        stage('Backend Tests') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:main-ci python manage.py test'
            }
        }

        stage('Django System Check') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:main-ci python manage.py check'
            }
        }

        stage('Build Frontend Image') {
            steps {
                bat 'docker build -t shopsphere-frontend:main-ci -f client/Dockerfile client'
            }
        }
    }

    post {
        success {
            echo 'Main CI completed successfully!'
        }
        failure {
            echo 'Main CI failed. Check the stage logs.'
        }
    }
}