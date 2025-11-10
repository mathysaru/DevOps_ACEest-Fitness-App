pipeline {
  agent any

  environment {
    DOCKER_REG = "docker.io/sarumathy25"
    IMAGE = "${env.DOCKER_REG}/aceest-fitness"
    K8S_NAMESPACE = "aceest"
    // Jenkins credentials IDs to create in Jenkins:
    // DOCKER_CREDENTIALS - username/password for Docker Hub
    // SONAR_TOKEN - secret text token for SonarQube
  }

  stages {
    stage('Checkout') {
      steps { checkout scm }
    }

    stage('Install & Unit tests') {
      steps {
        sh 'python3 -m pip install -r requirements.txt'
        sh 'pytest -q --junitxml=reports/junit.xml || true'
        junit 'reports/junit.xml'
      }
    }

    stage('SonarQube Analysis') {
      steps {
        withCredentials([string(credentialsId: 'SONAR_TOKEN', variable: 'SONAR_TOKEN')]) {
          withSonarQubeEnv('SonarQubeServer') {
            sh "sonar-scanner -Dsonar.login=${SONAR_TOKEN}"
          }
        }
      }
    }

    stage('Build Docker Image') {
      steps {
        script {
          def tag = "v${env.BUILD_NUMBER}"
          sh "docker build -t ${IMAGE}:${tag} ."
          sh "docker tag ${IMAGE}:${tag} ${IMAGE}:latest"
        }
      }
    }

    stage('Push to Registry') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'DOCKER_CREDENTIALS', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
          sh "echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin"
          sh "docker push ${IMAGE}:v${env.BUILD_NUMBER}"
          sh "docker push ${IMAGE}:latest"
        }
      }
    }

    stage('Deploy (Rolling)') {
      steps {
        sh "kubectl apply -f k8s/ns.yaml"
        sh "kubectl apply -f k8s/deployment-rolling.yaml -n aceest"
        sh "kubectl apply -f k8s/service.yaml -n aceest"
      }
    }
  }

  post {
    success {
      echo "Build and deploy succeeded."
    }
    failure {
      echo "Build failed."
    }
  }
}
