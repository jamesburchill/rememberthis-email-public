# Optional Postmark delivery for RememberThis.Email

Mail starts in local preview. No model, account, public endpoint or mail token is needed for the demo. You can enable outbound delivery, inbound signed email or both independently.

## Choose a destination

1. Complete the [local check](ACCEPTANCE-TEST.md) first. Use a separate, newly initialized non-demo DATA_DIR with synthetic data for the steps below.
2. Create your own [Postmark account](https://postmarkapp.com/) and a dedicated server. Check sending approval, limits, retention and pricing. Use a transactional stream with the default outbound settings.
3. Under Sender Signatures verify a single sender you control, or add your domain. For a domain, copy the exact DKIM and Return-Path records Postmark shows into your DNS host, then check verification in Postmark. Keep existing mailbox MX records. See [sender signatures](https://postmarkapp.com/support/article/how-do-i-verify-a-domain).
4. In that server’s API Tokens area store the **server** token in your secret manager. The app uses the [HTTPS Email API](https://postmarkapp.com/developer/api/email-api). Keep the account token, SMTP credentials and workspace key out of this configuration.

## Try without sending mail

In a fresh terminal in the repository, replace the example addresses with your verified sender and one owner address. Use a new directory name if this one exists. Save the generated workspace key privately.

```sh
export AI_PROVIDER=off
export DATA_DIR="$HOME/.local/share/rememberthis-email-mail-check"
.venv/bin/python app.py init
export MAIL_FROM='sender@example.com'
export MAIL_TO='owner@example.com'
export POSTMARK_TOKEN='POSTMARK_API_TEST'
export SEND_MAIL=yes
.venv/bin/python app.py serve
```

Create a reminder for two days from now using a local date and time. Expect a confirmation with a reference. To check a due alert, use a second reminder due within the next 24 hours. Confirm the time zone and lead interval first.

The [test token](https://postmarkapp.com/support/article/1213-best-practices-for-testing-your-emails-through-postmark) submits actual content to Postmark for validation without delivery. Use synthetic inputs only. The outbox can show sent for an accepted test. Expect no email or Activity entry. Without network access, skip this step and leave SEND_MAIL unset.

## Enable and verify delivery

Stop the trial. In a separate clean terminal create a new workspace as above without the test token. Inject POSTMARK_TOKEN privately using your secret manager. Set MAIL_FROM and MAIL_TO, then SEND_MAIL=yes, and restart serve. No .env file is loaded. With the recipient’s consent repeat the synthetic check. Confirm provider Activity and receipt before trusting delivery. Keep the app running. Local links open only on the workspace computer.

Check server token, sender verification, stream and account approval if rejected. The worker checks every 30 seconds. Check Activity before retrying an uncertain delivery. A preview is never automatically sent. Pending live mail can resume when re-enabled.

## Disconnect

Stop the process. Unset SEND_MAIL, POSTMARK_TOKEN, MAIL_FROM and MAIL_TO in the launching environment, remove any persisted injection and restart. Revoke an unused dedicated token at Postmark. Existing provider copies may remain.

Receiving mail has a [separate setup](INBOUND-EMAIL.md). It requires no outbound token.

For an isolated mail test set AI_PROVIDER=off. To process new mail with inference, review [AI.md](AI.md) and restart the relevant processes with matching provider settings. A cloud model may receive imported content independently of SEND_MAIL.
