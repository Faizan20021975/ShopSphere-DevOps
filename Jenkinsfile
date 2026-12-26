
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        CI_NET = "shopsphere-ci-${env.BUILD_NUMBER}"
        CI_DB  = "shopsphere-ci-db-${env.BUILD_NUMBER}"
    }

    stages {

        stage('Validate Environment') {
            steps {
                bat '''
                    if not exist .env copy .env.example .env
                    docker --version
                    docker compose version
                    docker compose config -q
                    set ENV_FILE=.env.prod.example
                    docker compose -f docker-compose.prod.yml --env-file .env.prod.example config -q
                '''
            }
        }

        stage('Build Docker Images') {
            steps {
                bat 'docker compose -p shopsphere-devops build backend frontend'
            }
        }

        stage('Backend Automated Tests (SQLite)') {
            steps {
                bat 'docker run --rm -e DEBUG=True -e DB_NAME= shopsphere-backend:dev python manage.py test'
            }
        }

        stage('Backend Automated Tests (PostgreSQL 17)') {
            steps {
                bat '''
                    docker network create %CI_NET% || exit /b 1
                    docker run -d --rm --name %CI_DB% --network %CI_NET% -e POSTGRES_DB=shopsphere_test -e POSTGRES_USER=shopsphere_test -e POSTGRES_PASSWORD=ci_pg_password_only postgres:17-alpine || exit /b 1

                    for /L %%i in (1,1,20) do (
                        docker exec %CI_DB% pg_isready -U shopsphere_test -d shopsphere_test >nul 2>&1
                        if not errorlevel 1 goto :pg_ready
                        ping -n 2 127.0.0.1 >nul
                    )
                    :pg_ready
                    docker exec %CI_DB% pg_isready -U shopsphere_test -d shopsphere_test || exit /b 1

                    docker run --rm --network %CI_NET% -e DEBUG=True -e DB_NAME=shopsphere_test -e DB_USER=shopsphere_test -e DB_PASSWORD=ci_pg_password_only -e DB_HOST=%CI_DB% -e DB_PORT=5432 shopsphere-backend:dev python manage.py test || exit /b 1
                '''
            }
        }

        stage('Backend System Check') {
            steps {
                bat '''
                    docker run --rm -e DEBUG=True -e DB_NAME= shopsphere-backend:dev python manage.py check || exit /b 1
                    docker run --rm -e DEBUG=False -e SECRET_KEY=ci-only-deploy-check-key-at-least-fifty-chars-long-0123456789 -e ALLOWED_HOSTS=example.com -e CORS_ALLOWED_ORIGINS=https://example.com -e DB_NAME= shopsphere-backend:dev python manage.py check --deploy --fail-level WARNING || exit /b 1
                '''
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
        always {
            bat '''
                docker stop %CI_DB% >nul 2>&1
                docker network rm %CI_NET% >nul 2>&1
                exit /b 0
            '''
        }

        success {
            echo 'ShopSphere CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'ShopSphere pipeline failed. Check the stage logs.'
        }
    }
}
