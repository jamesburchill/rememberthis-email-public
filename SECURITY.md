# Security

For a single trusted local operator. Do not expose the app or its Docker port to a public network. Keep the workspace private to the operating-system user. Browser cookies on localhost can cross ports. Do not share a browser with untrusted local services. Use encrypted disks and password-managed keys. Keep credentials outside Git and assistant conversations. The key is a bearer secret. While stopped, run python app.py rotate using the same environment to invalidate sessions and replace a lost key. Anyone with filesystem access can do this.

Review imported files before processing. Use resource isolation for untrusted PDFs, messages and models. Treat previews and model output as untrusted. Report security issues privately to the maintainer through an independently verified contact route. Do not attach keys, receipts, databases or mailbox contents.

Only expose the dedicated authenticated POST route described in [Inbound email](INBOUND-EMAIL.md). Keep the dashboard private. Protect the Basic credential and require signed direct mail. Restrict trusted senders at the provider.

## Inference

Use trusted weights and verify the actual daemon or cloud endpoint. A malicious document can mislead a model even with structured output. Check evidence before relying on a result. Never place credentials in an inbox. Limit process access to AI_API_KEY and rotate it if exposed. See [AI.md](AI.md).
