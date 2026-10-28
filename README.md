# Python CRUD API - Jenkins CI/CD Lab

A standard-library Python REST API with JSON storage, a Docker image, Jenkins pipeline,
and a local Jenkins Docker setup for macOS/Linux. See [the runbook](docs/RUNBOOK.md)
for the full setup and [submission notes](docs/SUBMISSION.md) for the evidence checklist
and analysis answers.

## Quick start

```sh
python3 -m unittest discover -s tests -v
# Run locally without Docker (Ctrl-C stops the server):
DATA_FILE=.local-data/messages.json PORT=5001 python3 app.py
```

In a second terminal:

```sh
curl -i http://localhost:5001/health
curl -i -X POST http://localhost:5001/messages \
  -H 'Content-Type: application/json' -d '{"message":"Pesan pertama"}'
curl -s http://localhost:5001/messages
curl -i -X DELETE 'http://localhost:5001/messages?index=0'
```

Stop the local Python process before Docker publishes the same port.

## Endpoints

| Method | Path | Result |
| --- | --- | --- |
| GET | `/` or `/health` | 200, status active |
| GET | `/messages` | 200, messages and total |
| POST | `/messages` | 201, message and UTC created_at |
| DELETE | `/messages?index=0` | 200, removed message |
| OPTIONS | any path | 200, CORS preflight headers |

POST requires an object containing a nonempty string `message`, up to 500 characters.
Malformed JSON, empty messages, and non-string values return 400. Missing or invalid
delete indices return 400; out-of-range indices return 404. Unknown endpoints return
404. Storage errors return 500 instead of silently replacing damaged data.

The lock protects read-modify-write operations within this single server process.
Atomic file replacement prevents partially written JSON. This storage design is for
one lab API instance; multiple replicas need a shared database.

## Docker and Jenkins

```sh
docker build -t python-crud-api:manual .
sh scripts/deploy.sh python-crud-api:manual
curl -i http://localhost:5001/health
# Build and start Jenkins:
sh scripts/start-jenkins.sh
```

Jenkins: http://localhost:8082. API: http://localhost:5001. The pipeline replaces `production-api-container` while
reusing `production-api-data`. It tags images by build number and commit SHA; `latest`
is updated only after the final health check succeeds. The pipeline has brief deployment
downtime and no automatic rollback.

Jenkins and the API share `jenkins-net`; Jenkins checks
`http://production-api-container:5000/health`. Its `localhost` would refer to the
Jenkins container itself. API and Jenkins host ports are bound to loopback.

## Task D enhancements

1. Automated HTTP integration tests for health, CRUD, validation, concurrency, and persistence.
2. Docker HEALTHCHECK plus an independent Jenkins curl health check.
3. Image tag `sha-<12-character-commit>` in addition to the Jenkins build number.

Docker HEALTHCHECK runs inside the API container and tracks its continuing health.
Jenkins curl verifies network reachability from Jenkins and fails the build if the
endpoint cannot be reached. An unhealthy container is not automatically restarted
by Docker merely because its health status changes.

## Real evidence

```sh
python3 scripts/evidence.py crud
python3 scripts/evidence.py before
# Trigger a new Jenkins deployment, wait until it succeeds, then:
python3 scripts/evidence.py after
```

These commands write actual results under `evidence/`, which is excluded from Git.
Do not run the before/after pair without a real deployment between them and claim
it proves container persistence. Save Jenkins build numbers/container IDs as well.
Never include credentials in source files, screenshots, logs, or the submission.

## Automatic webhook verification

The GitHub push integration was connected on 28 October 2026. A README commit is
used to verify that GitHub triggers the Jenkins pipeline without pressing Build Now.
