# Recover RememberThis.Email

With DATA_DIR pointing to the source, stop the service and run the following in the repository root. Choose fresh paths. A backup includes records, original files, mail history, access-key hash and session signing secret. Protect and encrypt it like the live database.

```sh
.venv/bin/python app.py status
.venv/bin/python app.py backup "$HOME/rememberthis-email-snapshot.db"
export DATA_DIR="$HOME/.local/share/rememberthis-email-restored"
unset INBOX OLLAMA_MODEL SEND_MAIL AI_API_KEY AI_CHAT_URL AI_MODEL AI_ALLOW_UPLOAD
export AI_PROVIDER=off
.venv/bin/python app.py restore "$HOME/rememberthis-email-snapshot.db"
.venv/bin/python app.py status
.venv/bin/python app.py serve
```

Compare counts, unlock with the original key and inspect a known record. Test the primary workflow in the restored copy. Waiting and in-flight mail becomes inspect. Review future schedules and provider history before reconnecting. Never run both schedulers against the same inbox. The backup excludes inbox files, credentials and environment settings. Back these up separately under access control. Preserve an untouched copy before an upgrade. Return to the earlier version and its matching database if validation fails.
