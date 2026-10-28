pipeline {
    agent any
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '15'))
        timeout(time: 20, unit: 'MINUTES')
    }
    triggers { githubPush() }
    environment {
        PYTHONUNBUFFERED = '1'
        IMAGE_NAME = 'python-crud-api'
        CONTAINER_NAME = 'production-api-container'
        VOLUME_NAME = 'production-api-data'
        NETWORK_NAME = 'jenkins-net'
        API_HOST_PORT = '5001'
    }
    stages {
        stage('1. Checkout Code') {
            steps {
                checkout scm
                script {
                    env.COMMIT_TAG = sh(script: 'git rev-parse --short=12 HEAD', returnStdout: true).trim()
                }
            }
        }
        stage('2. Code Syntax Verification') {
            steps { sh 'python3 -m py_compile app.py tests/test_api.py' }
        }
        stage('3. Automated Tests') {
            steps { sh 'python3 -m unittest discover -s tests -v' }
        }
        stage('4. Build Docker Image') {
            steps {
                sh '''
                    docker build -t "$IMAGE_NAME:$BUILD_NUMBER" -t "$IMAGE_NAME:sha-$COMMIT_TAG" .
                '''
            }
        }
        stage('5. Automated Deployment') {
            steps { sh 'sh scripts/deploy.sh "$IMAGE_NAME:$BUILD_NUMBER"' }
        }
        stage('6. Health Check') {
            steps {
                sh '''
                    curl --fail --silent --show-error --retry 10 --retry-connrefused --retry-delay 2 \
                        "http://$CONTAINER_NAME:5000/health"
                    docker logs --tail 20 "$CONTAINER_NAME"
                    docker tag "$IMAGE_NAME:$BUILD_NUMBER" "$IMAGE_NAME:latest"
                '''
            }
        }
    }
    post {
        success { echo 'Checkout, syntax, tests, build, deploy, and health check passed.' }
        failure {
            echo 'Pipeline failed. Inspect Console Output before retrying.'
            sh 'docker logs --tail 50 "$CONTAINER_NAME" || true'
        }
    }
}
