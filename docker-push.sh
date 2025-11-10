#!/usr/bin/env bash
# usage: ./docker-push.sh yourdockeruser/repo tag
IMG=$1
TAG=${2:-latest}
docker build -t ${IMG}:${TAG} .
docker push ${IMG}:${TAG}
