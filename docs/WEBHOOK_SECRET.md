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

End-to-end verification succeeded after reconnecting to a working network:
- Push commit: 2bfebf56eb35ade8040c882e9b952d25ea92fbc0.
- GitHub delivery: 075dc1b6-d334-11f1-821d-075d9a8d3156.
- Delivered at 29 October 2026, 07:59:45 WIB.
- X-Hub-Signature-256 present; signature value intentionally not recorded.
- Webhook response: HTTP 200.
- Jenkins build #5: Started by GitHub push by arelardya; Finished: SUCCESS.

Evidence: evidence/github-signed-delivery.json and evidence/jenkins-build-5-console.txt.
Earlier ngrok connection resets caused a 404 delivery while the tunnel was unavailable;
the successful signed push above confirms that issue was resolved.
