# Receive signed email in RememberThis.Email

The simplest route is to import a signed .eml locally. A trusted mail agent can also write untouched messages atomically into INBOX. Both paths require ALLOWED_SENDER and DKIM DNS lookups. The optional Postmark bridge below adds remote mail intake. Skip it if you cannot operate a private, authenticated HTTPS endpoint.

## Prepare a dedicated mailbox

Create a separate Postmark server for this workspace. Use the server’s inbound address directly. Leave your main MX records alone. Enable raw email inclusion (`RawEmailEnabled` in the [server settings](https://postmarkapp.com/developer/api/server-api)). Restrict delivery at the provider to your sender. Choose a sender that signs From, To and the complete body with DKIM using the exact From domain. DKIM authenticates a domain. Only trust a provider that enforces sender ownership.

## Start locally

Use a clean terminal with outbound mail unset and AI_PROVIDER=off for a mail-only test. From the repository root choose a new non-demo workspace. Substitute the exact two addresses below. Save the workspace key privately.

```sh
export AI_PROVIDER=off
export DATA_DIR="$HOME/.local/share/rememberthis-email-inbound"
export INBOX="$DATA_DIR/inbox"
export ALLOWED_SENDER='owner@example.com'
export POSTMARK_RECIPIENT='yourhash@inbound.postmarkapp.com'
.venv/bin/python app.py init
mkdir -m 700 "$INBOX"
.venv/bin/python app.py serve
```

Keep it running. In a second terminal in the same repository repeat only the five exports. Use a password manager to generate and inject POSTMARK_WEBHOOK_PASSWORD as 32–128 random ASCII letters, digits, hyphens or underscores. Keep it unique and separate from API tokens. Then run

```sh
export POSTMARK_INBOUND=yes
.venv/bin/python postmark_inbound.py
```

The listener uses 127.0.0.1:28472. An unauthenticated local check should return 401.

```sh
curl -i -X POST http://127.0.0.1:28472/postmark/inbound
```

## Connect Postmark

Use a dedicated HTTPS hostname and trusted reverse proxy on the receiver host. Forward only POST /postmark/inbound to that loopback port. Preserve the Authorization header. Never forward the dashboard. Restrict access to Postmark’s current webhook IP ranges where possible, rate-limit requests and exclude credentials, URLs, headers and bodies from logs. For example, a dedicated Caddy site could use

```caddyfile
mailhook.example.com {
    @hook {
        method POST
        path /postmark/inbound
    }
    handle @hook {
        reverse_proxy 127.0.0.1:28472
    }
    handle {
        respond 404
    }
}
```

Point only this hostname to your proxy, use a valid certificate and verify unrelated paths return 404. Configure the server’s [inbound webhook](https://postmarkapp.com/developer/webhooks/inbound-webhook) privately as `https://postmark:PASSWORD@mailhook.example.com/postmark/inbound` with your hostname and the generated password. The username is exactly postmark. Treat the complete URL as a secret. See [webhook authentication](https://postmarkapp.com/developer/webhooks/webhooks-overview).

## Signed-message check

From the allowed address write directly to the sole configured To address. Avoid Bcc, forwards and aliases. Send “Renew licence 2031-02-08 14:30” in the plain-text body, using a future date. Confirm the due time. Then send “Change text #REFERENCE Check insurance” with its ten-character reference and verify the deadline is unchanged. Authorized commands can also cancel reminders.

A 200 indicates local handoff or a duplicate. Check the app and INBOX/processed or INBOX/review after about 30 seconds. Redelivery of identical bytes should leave one record. A synthetic provider webhook without signed raw mail cannot complete this test.

- 401 means a missing or mismatched Basic credential.
- 400 means missing or malformed JSON or RawEmail. Check raw inclusion.
- 403 stops Postmark retries. Check OriginalRecipient, the signed To, From, DNS keys and intact full-body DKIM. Correct the cause before manually retrying.
- 413 indicates a limit of 6 MiB raw mail or 12 MiB JSON. Split large messages.
- For network or storage failures check receiver availability, disk space, permissions and provider retry history. Both processes must be available for prompt processing.

## Disconnect

Disable the provider webhook, remove its public route and stop the listener. Remove POSTMARK_INBOUND and the webhook credential. Stop the app and unset INBOX and ALLOWED_SENDER before restarting to stop folder intake too. Review local inbox copies, backups and provider retention. The database backup excludes this folder.

For an isolated mail test set AI_PROVIDER=off. To process new mail with inference, review [AI.md](AI.md) and restart the relevant processes with matching provider settings. A cloud model may receive imported content independently of SEND_MAIL.
