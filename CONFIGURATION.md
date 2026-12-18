# Configure RememberThis.Email

Set environment variables in the launching shell. No .env loader is used. Restart the service after changes.

| Variable | Behaviour |
|---|---|
| DATA_DIR | Defaults to ~/.local/share/rememberthis-email. Contains desk.db. Choose an isolated, private directory. |
| PORT | 28372 by default. Keep loopback binding. |
| TIME_ZONE | America/Toronto by default. Supply an IANA name before creating records. |
| INBOX | Optional absolute path to a dedicated local folder. Never use your general downloads directory. |
| OLLAMA_MODEL | Optional installed model name. Requests go to loopback port 11434. Leave unset for deterministic processing. |
| SEND_MAIL | Only yes enables external delivery to the configured owner. |
| POSTMARK_TOKEN | Your own Postmark server token injected by a secret manager. |
| MAIL_FROM and MAIL_TO | A verified sender and a single owner recipient. |

## Intake

The inbox accepts .eml only. Put the deadline or command in the plain text body. Set ALLOWED_SENDER to one exact address that you control. Have a trusted delivery agent save the original, unmodified RFC 5322 bytes atomically into this directory. The verifier requires a matching single From address and aligned full-body DKIM signature and performs DNS lookups. DKIM authenticates a domain, not an individual. Restrict delivery at your mail provider as well. Do not allow arbitrary uploads to this folder. There is no hosted inbound address.

The scanner moves inputs into processed or review below the selected folder. A failed file can be inspected and resubmitted after correction. Keep each file below 6 MiB. Repeated identical inputs are suppressed. Offline form imports require no watched folder.

## Optional services

The outbox defaults to local preview. Configure a fresh non-demo database and use synthetic records to verify settings before connecting any real source. Enable external delivery only with consent. Delivery uses the Postmark HTTPS API. Links point to this computer and require unlock. Use the same computer to open them. External mail is not required. Inspect uncertain outcomes at the provider before retrying. Only enable live mail for a trusted input directory. Use a local model that accepts the Ollama think=false setting. The app polls every 30 seconds and attempts one delivery per cycle. Failed connections and rate limits back off. A stopped worker cannot deliver.

Ollama is optional. Use locally installed weights whose licence and data handling you have checked. Use a local-only model. Confirm provider settings before passing documents to it. Model failures can block imports. Unset the variable to return to manual processing.

Use one deadline per line, e.g. “Renew insurance 2032-10-21 15:00”. Month names such as “March 5, 2032” also work. Date-only deadlines use 09:00 local. The default lead is 24 hours. A closer event may queue immediately. Unclear or past inputs require review. Check all times, especially daylight-saving changes. Open the record to correct its local time or lead hours. Add calendar files manually. An imported calendar event will not automatically change.

Use a 24-hour clock without named time zones. In a signed email body or the import box, use the first line for Change text #REFERENCE New wording, Set #REFERENCE 2032-10-21T14:30, Remind me 2 days before #REFERENCE or Cancel #REFERENCE. Use the displayed 10-character reference. A cancellation link opens the record for confirmation after unlock. Once queued, delivery cannot be cancelled through the edit form. A preview is not a delivered reminder. Keep the scheduler running. Do not rely solely on this service for critical deadlines.

## Guided setup

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)
