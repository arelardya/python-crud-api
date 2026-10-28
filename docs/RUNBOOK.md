# Setup and completion runbook

Run all project commands from the repository root. Account setup steps must be done
in your own signed-in browser or terminal. Never paste secret values into chat.

## 1. Check tools

```sh
docker version
docker compose version
git --version
python3 --version
```

Both the Docker client and server must be available. Open Docker Desktop if the server
is unavailable. If Docker Desktop cannot launch, repair or reinstall it from the
official Docker website before continuing. Do not delete existing Docker data.

## 2. Verify application locally

```sh
python3 -m unittest discover -s tests -v
docker build -t python-crud-api:manual .
sh scripts/deploy.sh python-crud-api:manual
curl -i http://localhost:5001/health
python3 scripts/evidence.py crud
```

This project uses host port **5001** because macOS Control Center is already listening
on 5000. Jenkins uses host port **8082** because an existing application uses 8080.
Inside the API container the application still listens on 5000; inside Jenkins its UI
still listens on 8080. The ngrok tunnel must target host port 8082.

If 5001 becomes occupied, set a free `API_HOST_PORT` in Jenkinsfile and in the manual
deploy environment, and pass `--base-url http://localhost:YOUR_PORT` to evidence.py.

## 3. Publish to GitHub

Create an empty private repository named `python-crud-api` on GitHub. Do not initialize
it with another README. Authenticate your Git client locally; Jenkins will use a
separate read-only PAT.

```sh
gh auth login -h github.com
git init -b main
git add .
git commit -m 'feat: add tested Python API and Jenkins CI/CD lab'
# Replace YOUR_USERNAME with your actual account:
git remote add origin https://github.com/YOUR_USERNAME/python-crud-api.git
git push -u origin main
```

Alternative after authenticating: `gh repo create python-crud-api --private --source=. --remote=origin --push`.
Only use that alternative if origin does not already exist and the repository does
not already exist. Never insert a PAT into the remote URL.

## 4. Start Jenkins

```sh
docker compose up -d --build
docker compose ps
docker exec jenkins-server docker version
docker exec jenkins-server python3 --version
```

Open http://localhost:8082. In your own terminal retrieve the initial password:

```sh
docker exec jenkins-server cat /var/jenkins_home/secrets/initialAdminPassword
```

Enter it in Jenkins, complete setup, install suggested plugins, and create an admin
account. Do not capture the password in submission evidence. The custom image already
includes Pipeline, Git, GitHub, and credentials support. This educational setup runs
Jenkins as root with the Docker socket mounted; it can control the host Docker engine.
Use only on a trusted lab computer. It is not a production isolation configuration.

The custom image installs a Linux Docker CLI. Mounting the host's macOS Docker binary
inside a Linux Jenkins container does not provide a compatible executable.

## 5. Create the checkout credential

In your GitHub browser account, create a fine-grained PAT for this repository only:

- Resource owner: the account or organization that owns the repository.
- Repository access: only `python-crud-api`.
- Contents: Read-only; Metadata: Read-only.
- Set an expiration suitable for your course. Complete organization approval if required.

Jenkins: Manage Jenkins > Credentials > System > Global credentials > Add Credentials.
Use **Username with password**, GitHub username, PAT in the password field, and ID
`github-pat-readonly`. Keep the PAT out of Jenkinsfile and screenshots.

## 6. Configure the pipeline job

New Item > `python-crud-api-pipeline` > Pipeline.

| Setting | Value |
| --- | --- |
| Definition | Pipeline script from SCM |
| SCM | Git |
| Repository URL | HTTPS URL of your actual repository |
| Credentials | github-pat-readonly |
| Branch Specifier | */main |
| Script Path | Jenkinsfile |
| Build Trigger | GitHub hook trigger for GITScm polling |

Save and run Build Now once. Confirm every stage succeeds. Jenkins needs an executor
on its built-in node for this lab because the installed tools and Docker socket are
on that node. This single-node lab uses `agent any`; use a dedicated label if adding
other agents later.

## 7. Connect ngrok and webhook

Install the macOS ngrok agent using the current official instructions. With Homebrew:

```sh
brew install ngrok/ngrok/ngrok
ngrok version
```

Sign into ngrok, obtain your authtoken, and configure it privately using the dashboard's
agent setup instructions. Do not put it in source control. Then run:

```sh
ngrok http 8082
```

Keep it running. Verify that its actual HTTPS forwarding URL opens the Jenkins login
page. In GitHub > repository Settings > Webhooks > Add webhook:

- Payload URL: `https://YOUR-ACTUAL-NGROK-DOMAIN/github-webhook/`
- Content type: application/json.
- Events: Just the push event.
- Active: checked.

The basic lab permits an empty webhook secret when Jenkins is not configured to verify
one. If you use a secret, configure the matching verification in Jenkins before testing;
a PAT is not a webhook secret. Do not disable Jenkins authentication or CSRF protection.

## 8. Prove the automatic build and persistence

First, create two messages and record the running container identity:

```sh
python3 scripts/evidence.py before
docker inspect --format '{{.Id}} {{.Image}}' production-api-container
```

Record the current successful Jenkins build number. Make a real README change, then:

```sh
git add README.md
git commit -m 'docs: verify automatic GitHub webhook build'
git push origin main
```

Do not press Build Now for this test. Confirm a NEW Jenkins build starts automatically,
its cause says GitHub push, and all stages succeed. Capture GitHub's successful push
delivery (not merely the webhook creation ping), delivery time, commit SHA, build number,
and the changed container identity. Then:

```sh
python3 scripts/evidence.py after
python3 scripts/evidence.py crud
curl -i http://localhost:5001/health
curl -s http://localhost:5001/messages
docker inspect --format '{{.Id}} {{.Image}}' production-api-container
docker inspect --format '{{json .Mounts}}' production-api-container
```

Keep the before/after JSON files and screenshots. Evidence scripts produce real output
only; they do not establish that Jenkins ran without the accompanying build evidence.

## 9. Troubleshooting

- API health works on the host but not Jenkins: check both containers are on `jenkins-net`;
  use `production-api-container:5000` from Jenkins, not `localhost:5000`.
- Checkout denied: confirm PAT expiration, selected repository, owner, permissions,
  and organization approval. Do not print the token to debug it.
- Docker daemon unavailable: start Docker Desktop; then run `docker version` again.
- Docker permission denied in Jenkins: confirm the Compose socket mount and lab user.
- Port conflict: inspect `docker ps` and `lsof -iTCP:5000 -sTCP:LISTEN`; use port 5001
  without stopping unrelated services.
- Webhook delivery fails: check ngrok is still running and the exact current URL ends
  in `/github-webhook/`. Check Recent Deliveries and Jenkins trigger settings.
- Deploy succeeds but health fails: inspect `docker logs production-api-container`
  and `docker inspect production-api-container`, fix the fault, or redeploy a known
  successful build with `sh scripts/deploy.sh python-crud-api:PREVIOUS_BUILD_NUMBER`.
  This manual rollback retains the same data volume; it does not reverse data changes.

## 10. Stop lab services when finished

Stop ngrok with Ctrl-C in its terminal. Stop Jenkins with `docker compose stop` and
stop the API with `docker stop production-api-container` if no longer needed.
These actions keep data. Do not remove `production-api-data` or `jenkins-data` unless
you intentionally want to delete their persistent contents.

## Official references

- Jenkins Docker installation: https://www.jenkins.io/doc/book/installing/docker/
- Docker bridge network DNS: https://docs.docker.com/engine/network/drivers/bridge/
- GitHub PATs: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- ngrok setup: https://ngrok.com/docs/getting-started/
