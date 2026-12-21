pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Frontend Lint & Production Build') {
            steps {
                bat 'docker build -t shopsphere-frontend:ci -f client/Dockerfile client'
            }
        }
    }

    post {
        success {
            echo 'Frontend CI completed successfully!'
        }
        failure {
            echo 'Frontend CI failed. Check the stage logs.'
        }
    }
}