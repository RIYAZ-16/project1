
pipeline {
    agent any

    environment {
        IMAGE_NAME = "grrajesh/single-server-devops-cicd"
        K8S_NAMESPACE = "devops-demo"
        K3S_API = "https://127.0.0.1:6443"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    set -eu

                    python3 -m venv .venv
                    . .venv/bin/activate

                    pip install --upgrade pip
                    pip install -r requirements-test.txt

                    pytest -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    set -eu

                    docker build \
                      -t ${IMAGE_NAME}:${BUILD_NUMBER} \
                      -t ${IMAGE_NAME}:latest .
                '''
            }
        }

        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    sh '''
                        set -eu

                        echo "$DOCKER_TOKEN" | docker login \
                          --username "$DOCKER_USER" \
                          --password-stdin

                        docker push ${IMAGE_NAME}:${BUILD_NUMBER}
                        docker push ${IMAGE_NAME}:latest

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'k3s-deployer-token',
                        variable: 'K8S_TOKEN'
                    ),
                    file(
                        credentialsId: 'k3s-server-ca',
                        variable: 'K8S_CA_FILE'
                    )
                ]) {
                    sh '''
                        set -eu

                        KUBECONFIG_FILE="$(mktemp)"
                        trap 'rm -f "$KUBECONFIG_FILE"' EXIT

                        CA_DATA="$(base64 -w 0 "$K8S_CA_FILE")"

                        cat > "$KUBECONFIG_FILE" <<EOF
apiVersion: v1
kind: Config

clusters:
- name: local-k3s
  cluster:
    certificate-authority-data: ${CA_DATA}
    server: ${K3S_API}

users:
- name: jenkins-deployer
  user:
    token: ${K8S_TOKEN}

contexts:
- name: training
  context:
    cluster: local-k3s
    user: jenkins-deployer
    namespace: ${K8S_NAMESPACE}

current-context: training
EOF

                        export KUBECONFIG="$KUBECONFIG_FILE"

                        kubectl apply -f k8s/service.yaml
                        kubectl apply -f k8s/deployment.yaml

                        kubectl set image deployment/webapp \
                          webapp=${IMAGE_NAME}:${BUILD_NUMBER} \
                          -n ${K8S_NAMESPACE}

                        kubectl rollout status deployment/webapp \
                          -n ${K8S_NAMESPACE} \
                          --timeout=180s

                        kubectl get pods \
                          -n ${K8S_NAMESPACE} \
                          -o wide
                    '''
                }
            }
        }

        stage('Smoke Test') {
            steps {
                sh '''
                    set -eu

                    for attempt in $(seq 1 12); do

                        if curl --fail --silent \
                          http://127.0.0.1:30080/healthz; then

                            echo "Application health check passed."
                            exit 0
                        fi

                        echo "Waiting for application endpoint (attempt ${attempt}/12)..."

                        sleep 5
                    done

                    echo "Application health check failed."
                    exit 1
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD pipeline completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Review the failed stage and console output.'
        }

        always {
            sh 'docker logout || true'
        }
    }
}
