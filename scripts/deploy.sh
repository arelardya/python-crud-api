#!/bin/sh
set -eu
image=${1:?Usage: sh scripts/deploy.sh IMAGE:TAG}
container=${CONTAINER_NAME:-production-api-container}
volume=${VOLUME_NAME:-production-api-data}
network=${NETWORK_NAME:-jenkins-net}
host_port=${API_HOST_PORT:-5001}
docker network inspect "$network" >/dev/null 2>&1 || docker network create "$network"
docker volume create "$volume" >/dev/null
if docker container inspect "$container" >/dev/null 2>&1; then
    docker stop "$container"
    docker rm "$container"
fi
docker run -d --name "$container" --restart unless-stopped \
    --network "$network" -p "127.0.0.1:$host_port:5000" \
    -v "$volume:/var/lib/backend_data" "$image"
count=0
while [ "$count" -lt 30 ]; do
    state=$(docker inspect --format '{{.State.Health.Status}}' "$container")
    if [ "$state" = healthy ]; then
        echo "Docker HEALTHCHECK passed for $container ($image)"
        exit 0
    fi
    if [ "$state" = unhealthy ]; then break; fi
    count=$((count + 1))
    sleep 2
done
docker logs --tail 50 "$container"
echo 'Container did not become healthy.' >&2
exit 1
