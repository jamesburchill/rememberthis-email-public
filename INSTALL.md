# Install RememberThis.Email

## Local installation

Use Python 3.13, pip, an IANA time-zone database and a current browser on macOS or Linux. Python packages require internet access on first installation or a prepared wheel directory. Use a new folder outside any live service. Run these commands from the repository root in a new terminal with no integration settings.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -q
export DATA_DIR="$HOME/.local/share/rememberthis-email-demo"
.venv/bin/python app.py init
.venv/bin/python app.py demo
.venv/bin/python app.py serve
```

Save the generated workspace key in a password manager. Keep the terminal private. Open http://127.0.0.1:28372/ and unlock with that key. Expect four synthetic records. Stop with Ctrl+C. To resume, export the same DATA_DIR and run serve only. Use a new empty DATA_DIR for real work and omit demo. Set up the owner key yourself in a trusted terminal. An assistant must never capture that output for your real account. The app refuses external mail from demo databases. Do not reuse a commercial database.

### Verify the workflow

Open a scheduled reminder. Note the ten-character reference and due time. Import “Change text #REFERENCE Check insurance” with that reference, then confirm the wording changed and the due time stayed fixed. Download the calendar file and cancel the reminder. Review the local outbox.

## Optional Docker Compose

Use a current Docker installation with Compose v2. From a fresh copy run the following. Each run command uses the project volume. Run only one instance at a time.

```sh
docker compose build
docker compose run --rm app init
docker compose run --rm app demo
docker compose up -d
docker compose logs --tail=10 app
docker compose stop
```

Visit the same local URL while the app is running. Keep the init output private. The default Compose configuration is local-only and has no host inbox or model bindings. Use the native setup for integrations. For backups with Compose stopped, run docker compose run --rm app backup /data/snapshot.db then docker compose cp app:/data/snapshot.db ./snapshot.db after a service container has been created. Keep that file outside source control. Restore to a different empty volume or use the native recovery steps. Never delete the data volume as part of an upgrade.

## After installation

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)

Use the native installation for mail integrations. Leave integrations off during the demo.

## Run with AI

The model reads the whole message and identifies what needs attention, including multiple events and relative cutoffs. The scheduler validates dates, applies time zones and queues alerts. Conflicting or missing dates can go to clarification. Start a separate native workspace with the [inference guide](AI.md). The demo and supplied Compose setup use manual mode. Existing operators should review the [upgrade notes](CHANGELOG.md) before importing new files.
