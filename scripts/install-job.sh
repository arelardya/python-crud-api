#!/bin/sh
# Install the initial job only; do not overwrite an existing Jenkins job.
set -eu
job_path=/var/jenkins_home/jobs/python-crud-api-pipeline
if docker exec jenkins-server test -f "$job_path/config.xml"; then
    echo 'Job already exists; skipping installation.'
    exit 0
fi
docker exec jenkins-server mkdir -p "$job_path"
docker cp infra/jobs/python-crud-api-pipeline/config.xml "jenkins-server:$job_path/config.xml"
docker restart jenkins-server >/dev/null
echo 'Job installed. Jenkins is restarting; login and add github-pat-readonly before building.'
