# Webhook signature verification - 29 October 2026

Jenkins GitHub plugin now uses Secret text credential github-webhook-secret.
The GitHub repository webhook uses the same generated random secret.
No secret values are stored in this document, source code, or evidence.
Temporary plaintext files and the one-time Jenkins init script were removed.

Actual local verification at /github-webhook/:
- Valid SHA-256 signature: HTTP 200.
- Incorrect signature: HTTP 400.
- Missing signature: HTTP 400.

Evidence: evidence/webhook-signature-tests.json.

The network has been reconnected and the public ngrok URL reaches Jenkins.
This documentation commit is used to test a new GitHub push with the configured
webhook secret. Record the resulting delivery and build before claiming success.
