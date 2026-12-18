# Check your RememberThis.Email installation

Follow [Install](INSTALL.md) in a new terminal and an empty demo workspace. Keep all integration settings unset. Run the native tests before starting the server. Expect OK. Open the local link, unlock privately and check that four records appear and the scheduler is active.

1. Open a Scheduled reminder and note its ten-character reference and local due time.
2. Import “Change text #REFERENCE Check insurance” with that reference. Verify the title changes and the time stays fixed.
3. Download the calendar file and check the event. Cancel the reminder and check its status and the local outbox. A downloaded calendar copy stays separate.

Stop with Ctrl+C and run `.venv/bin/python app.py serve` again with the same DATA_DIR. Unlock and check that the change survived. Do not run init or demo again. Check that no external message was sent. A preview is local.

If anything differs, record the release, Python version, failed step and sanitized error. See [Troubleshooting](TROUBLESHOOTING.md). Do not share a key, email, database or document.

## Optional integration checks

Use the [Postmark guide](POSTMARK-SETUP.md) for this separate trial in a fresh non-demo workspace.

Create a reminder for two days from now using a local date and time. Expect a confirmation with a reference. To check a due alert, use a second reminder due within the next 24 hours. Confirm the time zone and lead interval first.

The unit tests mock outbound calls. A successful API response does not prove inbox delivery.

For inbound, run the [signed-message check](INBOUND-EMAIL.md) separately. The automated tests use temporary signing keys and simulated DNS and HTTP. Only a real provider trial can verify your public proxy, sender and DNS.

## Verify resumed AI behaviour

Use [AI.md](AI.md) to create a separate local workspace. Paste “Your booking starts July 15, 2031 at 14:00 local time. Free cancellation ends exactly 48 hours before arrival. Remind me of the cancellation cutoff only.” Check for July 13 at 14:00 local time. Then try two different deadlines with 48 hours’ notice for each. A disputed date should prompt clarification. Use future dates. Repeat with a different model only if approved. Compare the decisions and evidence. Wording may vary. Record the provider, model and any discrepancy.
