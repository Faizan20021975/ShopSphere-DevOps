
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
                bat 'docker compose build backend frontend'
            }
        }

        stage('Backend System Check') {
            steps {
                bat 'docker compose run --rm --no-deps backend python manage.py check'
            }
        }
    }
}
