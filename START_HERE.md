# Lab completed - 28 October 2026

- Repository: https://github.com/arelardya/python-crud-api (private).
- Jenkins: http://localhost:8082/job/python-crud-api-pipeline/2/
- API: http://localhost:5001/health
- Automatic GitHub push build #2: SUCCESS.
- GitHub push delivery: HTTP 200.
- Two messages survived Jenkins replacing the API container.
- All 10 tests pass; Docker health checks and commit SHA tags are implemented.

## Submission

Read docs/SUBMISSION.md and fill in your NIM / class. The evidence directory contains
screenshots, Jenkins console output, curl responses, and persistence before/after files.
The submission ZIP includes the source, report, and evidence, without Git history or caches.
The repository is private; make sure your lecturer has the access required by your class.

## Run again

Docker Desktop must be running. Start Jenkins with `sh scripts/start-jenkins.sh`.
Start the tunnel with `ngrok http 8082` if it is stopped. Check the actual HTTPS URL
and update the repository webhook URL if it changes. The tested URL was
https://dreamt-unvented-veggie.ngrok-free.dev/github-webhook/.

The tunnel started during this session is currently running. Stop it with Ctrl-C in
its terminal, or ask the assistant to stop it when you finish the demo. Keep the
production-api-data volume to preserve the messages. See docs/RUNBOOK.md for full setup.
