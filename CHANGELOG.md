# 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for RememberThis.Email before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. The model reads the whole message and identifies what needs attention, including multiple events and relative cutoffs. The scheduler validates dates, applies time zones and queues alerts. Conflicting or missing dates can go to clarification.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.

**Upgrade** — Stop, back up and install dependencies in a fresh copy. Set AI_PROVIDER=off before starting an existing workspace to retain manual processing. Unsetting OLLAMA_MODEL now selects the default model. Test on a restored copy with INBOX and SEND_MAIL unset. New metadata uses the existing database. Keep the earlier installation and its matching backup for rollback. See [AI.md](AI.md).

# 1.0.0-rc.3

Added an optional, separately started Postmark receiver for signed direct email. Added a Postmark walkthrough, assistant prompt, no-model explanation and acceptance test. Local preview remains the default. No new dependencies or database migration.

# 1.0.0-rc.2

The new AI-CLOUD-ENABLEMENT-PROMPT.md guides an optional cloud integration in your own copy of RememberThis.Email. The README explains no-model, local Ollama and custom cloud options. The project page links to the prompt. The app still runs locally by default. No application code or dependencies changed.

# 1.0.0-rc.1

Initial self-hosted candidate with a single-owner workspace, synthetic workflow, optional integrations, backup and recovery. No migration from a hosted account is provided.
