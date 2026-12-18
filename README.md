# RememberThis.Email

Schedule reminders from your own messages and revise them without losing the due date.

A self-hosted, single-owner edition for people who want to run the software themselves. The app uses Python and SQLite. No hosted account, subscription or model is required for the sample workflow.

![Your reminders with four synthetic records](website/desktop.png)

## 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for RememberThis.Email before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. The model reads the whole message and identifies what needs attention, including multiple events and relative cutoffs. The scheduler validates dates, applies time zones and queues alerts. Conflicting or missing dates can go to clarification.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.

**[Start local AI or configure cloud inference](AI.md)** · [Cloud setup prompt](AI-CLOUD-ENABLEMENT-PROMPT.md)

## Check your installation and choose email options

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)

Your installation assistant is separate from the running app. A hosted assistant may receive what you share with it. Use synthetic records and keep real data and keys outside its workspace. Optional email delivery is a separate choice.

## Install with your AI assistant

Open this folder in your coding assistant. Give it [the setup prompt](AI-SETUP-PROMPT.md) and review its plan. Keep the generated key out of chat.

## Local installation and offline demo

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

## Your first input

Paste a whole message or import a signed email. Check each proposed deadline and edit it before relying on a notification.

```text
Renew licence 2031-02-08 14:30
```

Use natural language or signed email. In AI mode the signed plain-text body and text from supported .txt and .pdf attachments are interpreted together. Keep to eight attachments and ten pages per text PDF. Scans need text conversion. Only the signed body or a direct typed command can change an existing reminder by reference. Review the interpreted time, description, context and lead intervals. You can request up to eight distinct lead times, each between 0 and 8,760 hours. The default is 24 hours. Date-only events default to 09:00 local. Missed intervals can combine into one alert.

Use a 24-hour clock without named time zones. In a signed email body or the import box, use the first line for Change text #REFERENCE New wording, Set #REFERENCE 2032-10-21T14:30, Remind me 2 days before #REFERENCE or Cancel #REFERENCE. Use the displayed 10-character reference. A cancellation link opens the record for confirmation after unlock. Once queued, delivery cannot be cancelled through the edit form. A preview is not a delivered reminder. Keep the scheduler running. Do not rely solely on this service for critical deadlines.

## Operating costs and limits

Use your own machine and storage. Optional costs include cloud inference, hosting, backups, mail routing, Postmark messages and model hardware or electricity. The local preview sends nothing. The app runs only while the process and computer are awake. It has no public network hardening or multi-user administration. Keep separate users in isolated operating-system accounts and separate workspaces.

## Operator guide

- [Install and Docker](INSTALL.md) · [Configuration](CONFIGURATION.md) · [Architecture](ARCHITECTURE.md)
- [Privacy](PRIVACY.md) · [Security](SECURITY.md) · [Known limits](LIMITATIONS.md)
- [Backup and recovery](BACKUP-RESTORE.md) · [Troubleshooting](TROUBLESHOOTING.md) · [Support](SUPPORT.md)
- [Customize with an agent](AI-CUSTOMIZATION-PROMPT.md) · [Upgrade with an agent](AI-UPGRADE-PROMPT.md)
- [Contributing](CONTRIBUTING.md) · [Change log](CHANGELOG.md) · [Notices](NOTICE.md)

Original software is provided under [Apache 2.0](LICENSE). Third-party components retain their own terms. The project name identifies the original distribution. Use your own branding for forks.
