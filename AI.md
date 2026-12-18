# RememberThis.Email inference guide

## 1.0.0-rc.4 · Resuming the original AI logic

This release resumes the preliminary logic developed for RememberThis.Email before the public editions. The first public releases emphasized a model-free demonstration. In a normal workspace, AI once again performs the interpretation. The model reads the whole message and identifies what needs attention, including multiple events and relative cutoffs. The scheduler validates dates, applies time zones and queues alerts. Conflicting or missing dates can go to clarification.

Local inference is the default. You can select a compatible cloud model without changing the code or choose a limited manual mode. The synthetic demo remains model-free.

## First local run

Use the [native installation](INSTALL.md) and complete the offline demo separately. Install [Ollama](https://ollama.com/) on the same computer and start it. Select local weights that fit your machine and licence requirements. The example model supports structured JSON. Downloading weights needs internet access and disk space.

```sh
ollama pull qwen3.5:latest
ollama list
```

In a clean terminal, from the project root with dependencies installed, choose an unused directory. Keep the workspace key private.

```sh
export DATA_DIR="$HOME/.local/share/rememberthis-email-ai"
export AI_PROVIDER=local
export OLLAMA_MODEL=qwen3.5:latest
.venv/bin/python app.py init
.venv/bin/python app.py serve
```

Open the printed loopback address. Unlock and look for “AI · local”. To restart, repeat the exports and serve command only. The model runs when you import material. The app uses Ollama on 127.0.0.1:11434. Verify the daemon uses local weights and disable remote inference in the daemon if required. The application rejects model names containing cloud. OLLAMA_THINK defaults to no, which requests think=false. Set OLLAMA_THINK=yes to omit the override for models that need their own default.

Use natural language or signed email. In AI mode the signed plain-text body and text from supported .txt and .pdf attachments are interpreted together. Keep to eight attachments and ten pages per text PDF. Scans need text conversion. Only the signed body or a direct typed command can change an existing reminder by reference. Review the interpreted time, description, context and lead intervals. You can request up to eight distinct lead times, each between 0 and 8,760 hours. The default is 24 hours. Date-only events default to 09:00 local. Missed intervals can combine into one alert.

## Check with synthetic data

Paste “Your booking starts July 15, 2031 at 14:00 local time. Free cancellation ends exactly 48 hours before arrival. Remind me of the cancellation cutoff only.” Check for July 13 at 14:00 local time. Then try two different deadlines with 48 hours’ notice for each. A disputed date should prompt clarification. Use future dates.

## Choose a cloud provider

For an AI request the serialized text limit is 32,000 characters. Actual context limits depend on the model. Use a trusted HTTPS endpoint implementing [Chat Completions](https://platform.openai.com/docs/api-reference/chat/create), bearer authentication and strict JSON Schema responses. Providers with a different API need a compatible gateway. Check retention, jurisdiction, authorization and cost before enabling uploads. The provider can receive messages and text extracted from supported attachments, including dates, personal details and potentially sensitive correspondence. The service can process watched files automatically. Disconnect INBOX during trials.

Stop the app, use a separate non-demo workspace, and inject AI_API_KEY into the process environment with your secret manager. Never paste a credential into a prompt, tracked file or command history. Replace the placeholders before starting.

```sh
unset INBOX SEND_MAIL
export AI_PROVIDER=cloud
export AI_CHAT_URL='https://provider.example/v1/chat/completions'
export AI_MODEL='your-compatible-model'
export AI_ALLOW_UPLOAD=yes
.venv/bin/python app.py serve
```

Confirm “AI · cloud” and repeat the synthetic check. A cloud account can incur charges. The endpoint is supplied by you. Redirects are disabled. The app never falls back to another provider. An invalid or incomplete response can stop an import. Check the review folder before retrying. A provider may silently truncate input. Split large sources and check every result.

## Switch back or work manually

Stop the service. Remove any persistent cloud injection and restart in the same workspace after running

```sh
unset AI_API_KEY AI_CHAT_URL AI_MODEL AI_ALLOW_UPLOAD
export AI_PROVIDER=local
```

Set AI_PROVIDER=off for manual mode. The supplied Compose demo sets off because its loopback belongs to the container. Use the native path for inference. A database initialized with demo stays in manual mode and refuses cloud operation. Create a separate workspace for AI. Switching providers affects future imports. It does not reprocess existing records or erase provider copies.

Manual mode recognizes explicit dates, one event per line, and reference commands. In AI mode, an interval before an event needs a clear reference time. For best results include a single date with an explicit year and HH:MM time. Ambiguous local daylight-saving times require clarification. Check relative dates against the original message, particularly when forwarding old mail. Calendar downloads do not automatically update.
