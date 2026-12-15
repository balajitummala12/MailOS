# Operations and DevOps lab

## Architecture

The browser requests same-origin HTML, CSS and JavaScript. FastAPI validates sessions, roles and mailbox ownership on the server. SQLite stores metadata, settings and event history. A local encryption key protects selected fields. The operating-system account can read the database and key, so this design cannot protect against an untrusted host administrator. Use disk encryption and file permissions. Mail addresses, IDs, timestamps and activity metadata are not all encrypted.

One Python process owns a two-thread scan pool. Do not scale workers without moving scheduling, OAuth state and rate counters into shared infrastructure. Gmail history checkpoints and page cursors are separate. A session may finish before the entire index is complete. Large index searches and stats decrypt rows and can become slow. Keep an eye on Admin → Platform. A running request may finish after Stop. No guarantees of exactly-once processing or instant cancellation.

## Tests
 
The core automated suite also includes test_studio.py. Run python check_server.py with the main service stopped for isolated HTTP checks. Use a separate disposable environment for browser testing. OCR tests may be skipped if the optional host engine or test font is missing.

From an activated virtual environment run:

    python -m unittest
    node test_views.js
    python -m pip install playwright
    python -m playwright install chromium
    python browser_check.py

Stop any running instance before browser testing. Use disposable data. API tests use a temporary directory and fake Gmail responses. Node runs render functions against a simulated DOM. The optional browser check exercises two viewport sizes. GitHub Actions runs the checks on Windows and Linux after push. It does not deploy or use external credentials.

## Android after Windows acceptance

Install [Termux](https://termux.dev/) from an official source. Copy this source folder to Termux private home, excluding Windows .venv and data. Keep the phone on a trusted network. From the directory run:

    bash install-termux.sh

Subsequent starts use:

    bash start-termux.sh

Open http://127.0.0.1:8000 on the same phone. Initialize separately. Dependencies may require native builds, especially Pydantic and cryptography. Android version, available packages, thermal limits and battery restrictions need testing. The phone must remain powered and the process reachable. Stop other instances before migrating. For migration stop both installations and transfer the entire private data directory including master.key together over a protected channel. Do not copy it to public storage. Reauthorize Gmail where necessary.

## Containers and remote hosting

    docker build -t mailos:local .
    docker run --rm -p 127.0.0.1:8000:8000 -v mailos-data:/srv/data mailos:local

The volume retains local state. Initialize privately first. Use a compatible HTTPS reverse proxy preserving the original Host. MAILOS_ORIGIN must equal the exact external HTTPS origin without a path. Register that origin plus /oauth with Google. The app rejects other origins. Require independent access protection, production-grade sign-in controls, privacy review, service hardening and a stable hostname before external use. No public endpoint is provisioned. Container health checks assume the default local origin.

## Recovery

The scheduler keeps three weekly encrypted .mos files while running. Admin can also download one. They hold selected settings, member preferences, rules and tasks. User preferences are tied to current password hashes. Changing a password prevents older snapshots from matching. Restore under Admin with the same installation key. These snapshots do not restore mailboxes, missing users or credentials. Deleted member entries are removed from on-host snapshots. Exported copies must be managed separately. Loss of the local key prevents decryption.

## Full recovery drill

Stop MailOS. From the project folder with the environment activated, use these commands. Keep the passphrase outside the device.

    python vault.py export private.mos2
    python vault.py restore private.mos2 restored-data

Use a new destination folder. Never overwrite a working installation. The archive contains the database and encryption key inside a passphrase-encrypted stream. It includes private settings, authorizations and credentials. Store it offline. Restore drops active sessions, remembered devices, reports, bot authorization and active scanning. To test a restored copy, set MAILOS_DATA to the restored directory before launching, keeping the original offline. Rotate or delete old backups when removing users. Exported copies cannot be remotely erased. The system cannot recover a forgotten archive passphrase.

## Future bot contract

Enable in Admin after choosing one of the administrator's own accounts. Cancel the second prompt to issue a status-only grant. The token is displayed once. Use the Authorization header with Bearer and that token over a protected transport. Revoke in Admin. Missing or revoked access returns HTTP 403.

| Request | Required authorization and behavior |
|---|---|
| GET /integration/v1/status | Status only. Returns scanning and indexed counts. |
| POST /integration/v1/ask with JSON {"q":"count"} | Chat permission and an active selected account. Returns q, answer and refs. |
| POST /integration/v1/ask with JSON {"id":"message-id","draft":"Proposed reply"} | Chat permission plus explicit mailbox draft enablement and an active scan. Returns saved. Never sends. |

The bridge does not verify a WhatsApp sender. A future connector must authenticate the admin before relaying anything. Keep disabled until then. Chat entries share the selected account history. There is no external WhatsApp service in this package.

## DevOps practice

1. Observe the health endpoint while scanning the demo mailbox. Compare Eco with Balanced in Operations.
2. Read test_sync.py and test_extras.py for simulated provider and mail failures. Check the fallback and duplicate draft assertions.
3. Compare the configured profile limits with the synthetic concurrent read test in test_workspace.py. Measure actual latency and memory on the phone separately.
4. Test the restore procedure on disposable data. Check that old sessions are unavailable afterward.
5. Review the workflow in .github/workflows/test.yml. It runs validation on two operating systems without deploying private credentials.

## Remote configuration example

Caddyfile.example is an optional reverse proxy template. It expects MAILOS_HOST and an existing hostname, working routing and a local app. It does not solve carrier NAT, provide a public address or add independent identity protection. The template has not been exercised in this environment. Keep local binding and test privately first. No paid service is required for the demo.
