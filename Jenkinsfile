pipeline {
    agent any
    options { disableConcurrentBuilds() }
    triggers { githubPush() }
    environment {
        PATH         = "C:\\Users\\DELL\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin;${env.PATH}"
        IMAGE_TAG    = "${env.BUILD_NUMBER}"
        IMAGE        = "submission-portal:${env.BUILD_NUMBER}"
        DOCKER_TEST  = "portal-test-docker-${env.BUILD_NUMBER}"
        COMPOSE_TEST = "portal-test-compose-${env.BUILD_NUMBER}"
    }
    stages {
        stage('Docker versions') {
            steps {
                bat 'docker version'
                bat 'docker compose version'
            }
        }
        stage('Build') {
            steps { bat 'docker build -t %IMAGE% .' }
        }
        stage('Test with Docker') {
            steps {
                bat 'docker run --name %DOCKER_TEST% %IMAGE% python -m pytest -p no:cacheprovider --junitxml=/tmp/results.xml --junit-prefix=docker'
            }
            post {
                always {
                    bat 'docker cp %DOCKER_TEST%:/tmp/results.xml results-docker.xml || ver >nul'
                    bat 'docker rm -f %DOCKER_TEST% || ver >nul'
                }
            }
        }
        stage('Test with Compose') {
            steps { bat 'docker compose run --name %COMPOSE_TEST% test' }
            post {
                always {
                    bat 'docker cp %COMPOSE_TEST%:/tmp/results.xml results-compose.xml || ver >nul'
                    bat 'docker rm -f %COMPOSE_TEST% || ver >nul'
                }
            }
        }
        stage('Deploy') {
            steps { bat 'docker compose up -d --no-build portal' }
        }
        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                        usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                    bat '''
                        @echo off
                        set "DOCKER_CONFIG=%WORKSPACE%/.dockercfg"
                        echo %HUB_TOKEN%| docker login -u %HUB_USER% --password-stdin || exit /b 1
                        docker tag %IMAGE% %HUB_USER%/submission-portal:%GIT_COMMIT% || exit /b 1
                        docker push %HUB_USER%/submission-portal:%GIT_COMMIT% || exit /b 1
                        docker logout
                    '''
                }
            }
        }
        stage('Health check') {
            steps {
                bat 'docker compose up -d --no-build --wait --wait-timeout 90 portal'
                bat 'curl --fail --silent --show-error --retry 5 --retry-all-errors --output NUL --write-out "HTTP %%{http_code}" http://localhost:5000/'
            }
        }
    }
    post {
        always {
            junit testResults: 'results-*.xml', allowEmptyResults: true
            bat 'del /q results-*.xml 2>nul || ver >nul'
        }
    }
}
