# RememberThis.Email · Optional cloud AI

Use this only if you want to modify your own copy. Opening this guide changes nothing. The standard app works without a model. You can also [use local Ollama](CONFIGURATION.md) without making these changes.

Copy the following instructions into your coding assistant in a clean source checkout. Keep production data, mail, backups and credentials outside the assistant’s reach.

---

## Prompt for my coding assistant

Help me add an optional cloud AI provider to my copy of RememberThis.Email. Read AGENTS.md, README.md, CONFIGURATION.md, SECURITY.md, PRIVACY.md and the relevant code. Start with a read-only assessment. Use synthetic examples throughout.

Ask which provider, model and processing region I intend to use. Check its current official documentation for authentication, cost, retention, training use, deletion controls and supported inputs. Identify uncertainties and any third-party data I may lack permission to share. Show a realistic redacted request, its destination, expected monthly cost at my volume and a local alternative. Wait for my approval before editing.

## Reminder boundaries

Inspect `product.add`, including its `OLLAMA_MODEL` condition, and `workspace.suggest`. Keep signed mail verification and command parsing ahead of model processing. Keep Change text, Set, Cancel and lead-time commands entirely local. Never forward an entire thread, raw email, sender address, headers, attachments, reminder references, signed action links, calendar files or the outbox. Offer a preview of the smallest redacted deadline line. Skip processing when a safe excerpt is unavailable.

Allow a proposed title only if supported by that line. Keep the original time-zone rules and scheduling logic in `schedule.py` authoritative. Never let a model send mail, change an existing reminder or turn an ambiguous date into a scheduled one. Keep Postmark delivery settings independent of the model.

## Acceptance example

Use a synthetic booking with a fake confirmation code and a 2032-06-30 15:00 deadline. Verify the code never leaves the device. Change the title and compare the calendar timestamps before and after. Test a cancellation, unsigned mail, duplicate input, a daylight-saving gap, an ambiguous date and a provider timeout. Confirm none produces an unauthorized or duplicate reminder.

## Implementation and consent

1. Work on a separate local branch. Preserve my existing data, local model selection and no-model workflow. Keep fresh installations, examples and Docker defaults free of cloud inference. Installing a library or setting a key must never activate cloud processing.
2. Require a deliberate cloud selection and explicit consent before any outbound request. Start with a per-record preview and confirmation. Keep automatic inbox and folder processing local. Never switch providers or fall back to cloud automatically.
3. Use an approved HTTPS endpoint and a narrowly scoped credential from a local secret store. Do not request credentials in chat. Exclude keys, raw inputs and provider replies from logs, source control, error reports and backups. Treat content and model responses as untrusted data. Validate the response schema locally.
4. Bound request size, time, retries and spend. Show failures without silently uploading again. On failure preserve the local workflow and offer manual review. Keep the integration independent of external email delivery.
5. Run the existing suite and new tests with a fake provider. Prove zero cloud requests in default, local, disabled, cancelled and failed-local-model cases. Show the exact synthetic request captured by the fake. Ask separately before any live request, billable test, real-data transfer or deployment.
6. Document how to turn cloud processing off, clear pending requests, revoke the credential, restore the previous version and verify local operation with network calls blocked or mocked. Explain what the provider might retain after disabling it. Leave cloud mode off at handoff.
