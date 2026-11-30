pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
    }

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/Vikeyy0/cicd-demo-app.git')
        string(name: 'GIT_BRANCH', defaultValue: 'master')
        booleanParam(name: 'RUN_TESTS', defaultValue: true)
        booleanParam(name: 'DEPLOY', defaultValue: false)
        string(name: 'APP_PORT', defaultValue: '18080')
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                script {
                    if (!params.REPO_URL?.trim() ||
                        params.REPO_URL.trim() == 'YOUR_REPO_URL' ||
                        !params.GIT_BRANCH?.trim()) {
                        error('Укажите адрес репозитория и имя ветки')
                    }

                    git branch: params.GIT_BRANCH.trim(),
                        url: params.REPO_URL.trim()

                    env.COMMIT_SHA = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()

                    echo "Коммит: ${env.COMMIT_SHA}"
                    echo "Ветка: ${params.GIT_BRANCH}"
                    echo "Сборка: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    if (!params.REPO_URL?.trim() ||
                        !params.GIT_BRANCH?.trim()) {
                        error('REPO_URL и GIT_BRANCH не должны быть пустыми')
                    }

                    def port = params.APP_PORT?.trim() ?: ''
                    if (!(port ==~ '[0-9]{4,5}')) {
                        error('Порт должен быть целым числом 1024-65535')
                    }

                    int portNumber = port.toInteger()
                    if (portNumber < 1024 || portNumber > 65535) {
                        error('Порт должен быть в диапазоне 1024-65535')
                    }

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('Для деплоя нужно включить RUN_TESTS')
                    }

                    env.BIND_PORT = portNumber.toString()

                    def files = [
                        'src/calculator.py', 'src/http_app.py',
                        'tests/test_http_app.py', 'requirements.txt',
                        'requirements-ci.txt', 'Dockerfile',
                        '.dockerignore', 'Jenkinsfile', 'README.md',
                        'ansible/deploy.yml', 'ansible/requirements.yml'
                    ]

                    files.each { file ->
                        if (!fileExists(file)) {
                            error("Отсутствует файл: ${file}")
                        }
                    }
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements-ci.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps {
                sh '''
                    test_result=0
                    .venv/bin/coverage run --source=src -m unittest discover -s tests -v > test-output.txt 2>&1 || test_result=$?
                    cat test-output.txt
                    .venv/bin/coverage xml -o coverage.xml
                    exit "$test_result"
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.IMAGE_NAME = "student-app:${env.BUILD_NUMBER}-${env.COMMIT_SHA.take(8)}"
                }
                sh 'docker --host unix:///var/run/docker.sock build -t "$IMAGE_NAME" .'
            }
        }

        stage('Deploy') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    .venv/bin/ansible-galaxy collection install -r ansible/requirements.yml
                    .venv/bin/ansible-playbook -i localhost, ansible/deploy.yml --syntax-check -e "app_image=$IMAGE_NAME app_port=$BIND_PORT"
                    .venv/bin/ansible-playbook -i localhost, ansible/deploy.yml -e "app_image=$IMAGE_NAME app_port=$BIND_PORT"
                '''
            }
        }

        stage('Verify') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    http_code=$(curl --noproxy '*' --fail --silent --show-error --max-time 10 --output verify.json --write-out '%{http_code}' "http://127.0.0.1:$BIND_PORT/health")
                    test "$http_code" = 200
                    cat verify.json
                    .venv/bin/python -c 'import json; data = json.load(open("verify.json")); assert data == {"status": "ok"}, data'
                '''
            }
        }
    }

    post {
        always {
            script {
                echo "Итог сборки: ${currentBuild.currentResult}"

                writeFile file: 'build-info.txt', text: """STATUS=${currentBuild.currentResult}
SHA=${env.COMMIT_SHA ?: 'n/a'}
BRANCH=${params.GIT_BRANCH ?: 'n/a'}
BUILD_NUMBER=${env.BUILD_NUMBER}
IMAGE=${env.IMAGE_NAME ?: 'not-built'}
APP_PORT=${params.APP_PORT ?: 'n/a'}
"""
            }

            archiveArtifacts artifacts: 'build-info.txt,coverage.xml,test-output.txt,verify.json',
                             allowEmptyArchive: true
        }
    }
}
