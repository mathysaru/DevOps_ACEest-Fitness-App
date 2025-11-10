#!/usr/bin/env bash
IMAGE=$1
CT=$(docker create $IMAGE)
docker cp $CT:/app app-in-container || true
docker start $CT
docker exec $CT pytest -q || exit 1
docker rm -f $CT
