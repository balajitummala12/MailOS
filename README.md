# MailOS

Search across indexed Gmail messages, review priorities and prepare reply drafts. MailOS is under development. Search results depend on sync coverage. Review drafts and AI answers before using them.

## Run locally with Docker

From this folder, run the following commands for a new installation.

```sh
docker build -t mailos:3.9 .
docker run -d --name mailos -p 127.0.0.1:8000:8000 -v mailos-data:/srv/data mailos:3.9
```

Open [MailOS](http://127.0.0.1:8000) on the Docker host. Set up the DEVOURER administrator locally, then try the sample inbox. Use Accounts for Gmail setup. Keep client credentials private.

## Existing deployments

Keep your existing data mount and configuration. The example above creates a new volume. Use a single worker per data directory. Before migrating, stop the app and back up the entire directory, including mail.db and master.key. Keep them together and encrypted. See [Security](SECURITY.md).

For remote access, initialize locally first. Use an HTTPS reverse proxy that preserves the Host header. Set MAILOS_ORIGIN to the exact HTTPS origin without a trailing slash. Register that origin followed by /oauth as the Gmail redirect URI.

## Maintenance

Run vault.py, migrate.py and recover.py from the source checkout with Python dependencies installed and the app stopped. These tools are outside the runtime image. The migration utility uses a desktop folder picker when run directly.

## Tests

Use Python 3.12 and Node.js in a development environment.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
node --check app.js
```
