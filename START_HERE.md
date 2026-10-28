# Your lab: current state and next actions

Prepared on 28 October 2026 (WIB).

## Already done

- Private repository: https://github.com/arelardya/python-crud-api
- API is running: http://localhost:5001/health
- Jenkins is running: http://localhost:8082
- Job `python-crud-api-pipeline` is preconfigured for the repository, main branch,
  Jenkinsfile, credential ID github-pat-readonly, and GitHub push trigger.
- Docker and ngrok are installed; Docker Desktop is running.
- All 10 API tests pass on the Mac and in the Python 3.11 Docker image.
- CRUD validation works against the real container.
- Two messages survived a manual container replacement with production-api-data mounted.
- Three Task D improvements are implemented: tests, HEALTHCHECK, commit SHA tags.
- Analysis answers and the actual setup troubleshooting incident are in docs/SUBMISSION.md.

The assignment is **not yet fully complete**. A successful Jenkins build, automatic
GitHub push trigger, and persistence across a Jenkins deployment still need proof.
Current before/after evidence documents a manual Docker deployment only.

## 1. Unlock Jenkins and create your admin account

From your own terminal, run:

```sh
docker exec jenkins-server cat /var/jenkins_home/secrets/initialAdminPassword
```

Enter that password at http://localhost:8082, install suggested plugins if prompted,
and create your administrator account. Keep the password private. The pipeline job
should appear after setup; no need to create it again.

## 2. Add a read-only GitHub credential

Create a fine-grained PAT at https://github.com/settings/personal-access-tokens/new
for owner **arelardya**, selected repository **python-crud-api**, with Contents:
Read-only and Metadata: Read-only. Set an appropriate expiration.

In Jenkins > Manage Jenkins > Credentials > System > Global credentials:

- Add Credentials > Username with password.
- Username: arelardya.
- Password: paste the new PAT privately.
- ID: github-pat-readonly.

Run Build Now on python-crud-api-pipeline once and confirm all six stages pass.
The existing GitHub CLI login is for publishing your code; it does not replace this
separate least-privilege Jenkins credential.

## 3. Authenticate ngrok

Sign in at https://dashboard.ngrok.com/ and obtain your authtoken. Configure the agent
privately in your own terminal using its setup instructions. Then run:

```sh
ngrok http 8082
```

Keep that terminal open. The target is **8082**, because 8080 belongs to another project.

## 4. Finish the webhook and collect proof

Tell the assistant when steps 1-3 are done. The remaining work is to:

1. Add the repository webhook with the actual ngrok HTTPS URL plus `/github-webhook/`.
2. Create two messages and capture the current build/container identity.
3. Commit and push a README change; observe a NEW automatic Jenkins build.
4. Verify both messages remain after Jenkins replaces the container.
5. Save the successful push delivery, build screenshots, Console Output, and curl results.
6. Update the submission checklist to reflect the observed results.

Do not paste passwords, PATs, or ngrok authtokens into chat. Share only completion
status and non-secret URLs if needed. Full instructions are in docs/RUNBOOK.md.
