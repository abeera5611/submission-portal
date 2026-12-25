pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timestamps()
    }

    triggers {
        githubPush()
    }

    environment {
        IMAGE_TAG = "${env.BUILD_NUMBER}"
        IMAGE     = "submission-portal:${env.BUILD_NUMBER}"
        DOCKER_TEST  = "portal-test-docker-${env.BUILD_NUMBER}"
        COMPOSE_TEST = "portal-test-compose-${env.BUILD_NUMBER}"
    }

    stages {
        stage('Docker versions') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t "$IMAGE" .'
            }
        }

        stage('Test with Docker') {
            steps {
                sh 'docker run --name "$DOCKER_TEST" "$IMAGE" python -m pytest -p no:cacheprovider --junitxml=/tmp/results.xml --junit-prefix=docker'
            }
            post {
                always {
                    sh 'docker cp "$DOCKER_TEST":/tmp/results.xml results-docker.xml || true'
                    sh 'docker rm -f "$DOCKER_TEST" || true'
                }
            }
        }

        stage('Test with Compose') {
            steps {
                sh 'docker compose run --name "$COMPOSE_TEST" test'
            }
            post {
                always {
                    sh 'docker cp "$COMPOSE_TEST":/tmp/results.xml results-compose.xml || true'
                    sh 'docker rm -f "$COMPOSE_TEST" || true'
                }
            }
        }

        stage('Deploy') {
            steps {
                sh 'docker compose up -d --no-build portal'
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                        usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                    sh '''
                        export DOCKER_CONFIG="$(mktemp -d)"
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT
                        echo "$HUB_TOKEN" | docker login -u "$HUB_USER" --password-stdin
                        docker tag "$IMAGE" "$HUB_USER/submission-portal:$GIT_COMMIT"
                        docker push "$HUB_USER/submission-portal:$GIT_COMMIT"
                    '''
                }
            }
        }

        stage('Health check') {
            steps {
                sh 'docker compose up -d --no-build --wait --wait-timeout 90 portal'
                sh 'curl --fail --silent --show-error --retry 5 --retry-all-errors --output /dev/null --write-out "HTTP %{http_code}\\n" http://host.docker.internal:5000/'
            }
        }
    }

    post {
        always {
            junit testResults: 'results-*.xml', allowEmptyResults: true
            sh 'rm -f results-*.xml'
        }
    }
}
