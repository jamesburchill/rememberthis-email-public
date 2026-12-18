# Troubleshooting

- Can’t unlock? Confirm DATA_DIR and port. Check the key, then use the stopped-service rotation procedure.
- Scheduler warning? Leave serve running. Check folder permissions, available disk space, model availability and time zone. Only one process should own the inbox.
- Missing input? Look in review, check the file type and remove duplicate submissions. Never enable trust shortcuts.
- Mail missing? Check preview versus live mode, the single recipient and the provider dashboard. Review inspect or sending before retrying. A retry after acceptance can duplicate mail.
- Package install failed? Use Python 3.13, a fresh virtual environment and trusted package sources. Linux may require time-zone data. Retry with the pinned requirements.
- To upgrade, stop, back up, install a fresh copy, test on the restored database with outbound services off, then switch paths only after approval.

## AI checks

Check the mode in the dashboard and run `ollama list`. Confirm the model is installed and supports the requested input. Split long inputs. For cloud mode check the full endpoint, model, permission and schema support. Credentials are never required in a bug report. Review [AI.md](AI.md) for a clean trial.
