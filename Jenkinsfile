pipeline {
    agent any

    environment {
        APP_NAME   = 'notes-app'
        IMAGE      = "notes-app:${BUILD_NUMBER}"
        CONTAINER  = 'notes-app'
        HOST_PORT  = '5000'
        DATA_VOL   = 'notes-data'     // named Docker volume -> notes persist across deploys
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()                  // fires on GitHub webhook
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Test') {
            steps {
                // Run tests inside a throwaway Python container,
                // so the EC2 host doesn't need Python installed.
                sh '''
                  docker run --rm -v "$WORKSPACE":/src -w /src python:3.12-slim \
                    sh -c "pip install -q -r requirements.txt && pytest -v"
                '''
            }
        }

        stage('Build Image') {
            steps {
                sh 'docker build -t $IMAGE -t notes-app:latest .'
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                  docker rm -f $CONTAINER || true
                  docker run -d --name $CONTAINER \
                    --restart unless-stopped \
                    -p $HOST_PORT:5000 \
                    -v $DATA_VOL:/app/data \
                    -e APP_VERSION=$BUILD_NUMBER \
                    $IMAGE
                '''
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                  for i in $(seq 1 10); do
                    if curl -fs http://localhost:$HOST_PORT/health; then
                      echo "\\nApp is healthy"; exit 0
                    fi
                    echo "Waiting for app... ($i)"; sleep 3
                  done
                  echo "Health check failed"; docker logs $CONTAINER; exit 1
                '''
            }
        }
    }

    post {
        success {
            echo "Deployed build #${BUILD_NUMBER} -> http://<EC2-PUBLIC-IP>:${HOST_PORT}"
        }
        always {
            // keep the last few images, clean the rest
            sh 'docker image prune -f || true'
        }
    }
}
