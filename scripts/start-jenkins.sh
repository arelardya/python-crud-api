#!/bin/sh
set -eu
docker network inspect jenkins-net >/dev/null 2>&1 || docker network create jenkins-net
docker compose up -d --build
