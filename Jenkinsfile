pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Build Backend Image') {
            steps {
                bat 'docker build -t shopsphere-backend:ci -f server/Dockerfile server'
            }
        }

        stage('Backend Automated Tests') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:ci python manage.py test'
            }
        }

        stage('Django System Check') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:ci python manage.py check'
            }
        }
    }

    post {
        success {
            echo 'Backend CI completed successfully!'
        }
        failure {
            echo 'Backend CI failed. Check the stage logs.'
        }
    }
}
