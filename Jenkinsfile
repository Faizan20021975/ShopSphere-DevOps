
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

        stage('Validate Environment') {
            steps {
                bat '''
                    if not exist .env copy .env.example .env
                    docker --version
                    docker compose version
                    docker compose config -q
                '''
            }
        }

        stage('Build Docker Images') {
            steps {
                bat 'docker compose -p shopsphere-devops build backend frontend'
            }
        }

        stage('Backend Automated Tests') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:dev python manage.py test'
            }
        }

        stage('Backend System Check') {
            steps {
                bat 'docker run --rm -e DB_NAME= shopsphere-backend:dev python manage.py check'
            }
        }

        stage('Deploy ShopSphere') {
            when {
                branch 'devops/faizan'
            }
            steps {
                bat 'docker compose -p shopsphere-devops up -d --remove-orphans'
            }
        }
    }

    post {
        success {
            echo 'ShopSphere CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'ShopSphere pipeline failed. Check the stage logs.'
        }
    }
}
