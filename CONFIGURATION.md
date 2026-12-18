# Configure RememberThis.Email

Set environment variables in the launching shell. No .env loader is used. Restart the service after changes.

| Variable | Behaviour |
|---|---|
| DATA_DIR | Defaults to ~/.local/share/rememberthis-email. Contains desk.db. Choose an isolated, private directory. |
| PORT | 28372 by default. Keep loopback binding. |
| TIME_ZONE | America/Toronto by default. Supply an IANA name before creating records. |
| INBOX | Optional absolute path to a dedicated local folder. Never use your general downloads directory. |
| AI_PROVIDER | local by default, cloud by explicit choice, off for manual mode |
| OLLAMA_MODEL | Installed local weights, default qwen3.5:latest |
| OLLAMA_THINK | no requests think=false, yes uses the model default |
| AI_CHAT_URL and AI_MODEL | Full compatible HTTPS chat endpoint and model ID |
| AI_API_KEY and AI_ALLOW_UPLOAD | Private bearer credential and explicit yes for cloud access |
| SEND_MAIL | Only yes enables external delivery to the configured owner. |
| POSTMARK_TOKEN | Your own Postmark server token injected by a secret manager. |
| MAIL_FROM and MAIL_TO | A verified sender and a single owner recipient. |

## Intake

The inbox accepts .eml only. Put the deadline or command in the plain text body. Set ALLOWED_SENDER to one exact address that you control. Have a trusted delivery agent save the original, unmodified RFC 5322 bytes atomically into this directory. The verifier requires a matching single From address and aligned full-body DKIM signature and performs DNS lookups. DKIM authenticates a domain, not an individual. Restrict delivery at your mail provider as well. Do not allow arbitrary uploads to this folder. There is no hosted inbound address.

The scanner moves inputs into processed or review below the selected folder. A failed file can be inspected and resubmitted after correction. Keep each file below 6 MiB. Repeated identical inputs are suppressed. Offline form imports require no watched folder.

## Optional services

The outbox defaults to local preview. Configure a fresh non-demo database and use synthetic records to verify settings before connecting any real source. Enable external delivery only with consent. Delivery uses the Postmark HTTPS API. Links point to this computer and require unlock. Use the same computer to open them. External mail is not required. Inspect uncertain outcomes at the provider before retrying. Only enable live mail for a trusted input directory. The app polls every 30 seconds and attempts one delivery per cycle. Failed connections and rate limits back off. A stopped worker cannot deliver.

For provider setup and sample inputs see [AI.md](AI.md). Demo workspaces remain manual.

Use natural language or signed email. In AI mode the signed plain-text body and text from supported .txt and .pdf attachments are interpreted together. Keep to eight attachments and ten pages per text PDF. Scans need text conversion. Only the signed body or a direct typed command can change an existing reminder by reference. Review the interpreted time, description, context and lead intervals. You can request up to eight distinct lead times, each between 0 and 8,760 hours. The default is 24 hours. Date-only events default to 09:00 local. Missed intervals can combine into one alert.

Use a 24-hour clock without named time zones. In a signed email body or the import box, use the first line for Change text #REFERENCE New wording, Set #REFERENCE 2032-10-21T14:30, Remind me 2 days before #REFERENCE or Cancel #REFERENCE. Use the displayed 10-character reference. A cancellation link opens the record for confirmation after unlock. Once queued, delivery cannot be cancelled through the edit form. A preview is not a delivered reminder. Keep the scheduler running. Do not rely solely on this service for critical deadlines.

## Guided setup

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

[Acceptance test](ACCEPTANCE-TEST.md) · [Postmark setup](POSTMARK-SETUP.md) · [Mail setup prompt](AI-POSTMARK-ENABLEMENT-PROMPT.md) · [Inbound email](INBOUND-EMAIL.md)
