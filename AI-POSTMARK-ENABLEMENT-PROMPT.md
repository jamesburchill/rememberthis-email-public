# RememberThis.Email mail setup prompt

Copy the following into your coding assistant.

> Help me configure RememberThis.Email in my own installation. Read AGENTS.md and the referenced guides, POSTMARK-SETUP.md, ACCEPTANCE-TEST.md and PRIVACY.md. Start in local preview. Read INBOUND-EMAIL.md. Ask whether I want outbound, inbound or both. Keep the webhook separate from the dashboard and preserve signed To and From checks. Explain the proxy, DNS and retention requirements. Show me the plan, what leaves my machine, costs and rollback before making changes.
>
> Use a fresh synthetic workspace. Never display, collect or commit mail credentials, webhook URLs with credentials, workspace keys or private records. Let me enter secrets privately. Obtain approval before changes to external services, DNS, network exposure, paid actions or submitting anything to Postmark, including test requests. Keep AI off. Run the offline tests first.
>
> For an approved outbound trial use the provider test token with synthetic data only. Create a reminder for two days from now using a local date and time. Expect a confirmation with a reference. To check a due alert, use a second reminder due within the next 24 hours. Confirm the time zone and lead interval first. Distinguish API acceptance, delivery and receipt. Report what you verified and what remains untested. Leave external access disabled unless I explicitly ask to keep it.

For an isolated mail test set AI_PROVIDER=off. To process new mail with inference, review [AI.md](AI.md) and restart the relevant processes with matching provider settings. A cloud model may receive imported content independently of SEND_MAIL.
