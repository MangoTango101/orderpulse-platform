pipeline {
  agent any
  environment {
    DOCKERHUB = credentials('dockerhub-credentials')
    IMAGE_TAG = "${env.BUILD_NUMBER}"
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Java Test') {
      steps { dir('java-order-service') { sh 'mvn -B verify' } }
    }
    stage('Python Test') {
      steps {
        dir('python-risk-service') {
          sh 'python3 -m venv .venv'
          sh '. .venv/bin/activate && pip install -e ".[dev]" && ruff check app tests && pytest -q'
        }
      }
    }
    stage('SonarQube') {
      steps {
        script {
          def scannerHome = tool 'sonar-scanner'
          withSonarQubeEnv('sonarqube') {
            sh "${scannerHome}/bin/sonar-scanner"
          }
        }
      }
    }
    stage('Build Images') {
      steps {
        sh 'docker build -t $DOCKERHUB_USR/orderpulse-order:$IMAGE_TAG java-order-service'
        sh 'docker build -t $DOCKERHUB_USR/orderpulse-risk:$IMAGE_TAG python-risk-service'
      }
    }
    stage('Push Images') {
      when { branch 'main' }
      steps {
        sh 'echo $DOCKERHUB_PSW | docker login -u $DOCKERHUB_USR --password-stdin'
        sh 'docker push $DOCKERHUB_USR/orderpulse-order:$IMAGE_TAG'
        sh 'docker push $DOCKERHUB_USR/orderpulse-risk:$IMAGE_TAG'
      }
    }
    stage('Manifest Check') {
      steps {
        sh '''
          if kubectl cluster-info >/dev/null 2>&1; then
            kubectl apply --dry-run=client -f k8s/base/
          else
            echo "No Kubernetes cluster configured for this agent; skipping manifest validation."
          fi
        '''
      }
    }
  }
  post { always { junit allowEmptyResults: true, testResults: '**/target/surefire-reports/*.xml' } }
}
