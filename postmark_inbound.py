"""Optional Postmark receiver. Only the separate loopback listener has this route."""
import base64
import hmac
import os
from pathlib import Path
import re
import tempfile

from flask import Flask, abort, request
from waitress import serve

import signed
import workspace as w
from settings import PORT

MAX_JSON = 12 * 1024 * 1024


def create_app():
    env = os.environ
    w.check(env.get("POSTMARK_INBOUND") == "yes", "Inbound is disabled.")
    password = env.get("POSTMARK_WEBHOOK_PASSWORD", "")
    w.check(re.fullmatch(r"[A-Za-z0-9_-]{32,128}", password), "Use a new webhook password.")
    recipient = env.get("POSTMARK_RECIPIENT", "").lower()
    for address in (recipient, env.get("ALLOWED_SENDER", "")):
        w.check(re.fullmatch(r"[^@\s,;]+@[^@\s,;]+", address, re.ASCII) and address.isascii(),
                "Set one sender and one recipient.")
    folder = Path(env.get("INBOX", ""))
    w.check(folder.is_absolute() and folder.is_dir() and not folder.is_symlink()
            and folder.stat().st_uid == os.getuid() and not folder.stat().st_mode & 0o077,
            "Set INBOX to a private directory you own (0700).")
    w.load()
    with w.db() as c:
        w.check(not c.execute("select 1 from seen where hash='demo'").fetchone(),
                "Use a separate non-demo workspace.")

    receiver = Flask(__name__, static_folder=None)
    receiver.config["MAX_CONTENT_LENGTH"] = MAX_JSON
    expected = b"Basic " + base64.b64encode(("postmark:" + password).encode())

    @receiver.post("/postmark/inbound")
    def inbound():
        auth = request.headers.get("Authorization", "").encode()
        if not hmac.compare_digest(auth, expected):
            abort(401)
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("RawEmail"), str):
            abort(400)
        address = data.get("OriginalRecipient")
        if not isinstance(address, str) or address.lower() != recipient:
            abort(403)
        try:
            raw = data["RawEmail"].encode("utf-8")
            if raw and b":" not in raw:
                # Accept a strictly encoded MIME message as well as literal RFC 5322 text.
                if len(raw) > 8 * 1024 * 1024:
                    abort(413)
                raw = base64.b64decode(raw, validate=True)
            if not 0 < len(raw) <= w.LIMIT:
                abort(413)
            # Never trust the parsed From, TextBody or Attachments from JSON.
            signed.receive(raw, recipient=recipient)
        except ValueError:
            abort(403)
        digest = w.digest(raw)
        with w.db() as c:
            if c.execute("select 1 from seen where hash=?", (digest,)).fetchone():
                return "OK"
        # Publish complete files only. Concurrent retries share a name.
        with tempfile.NamedTemporaryFile(dir=folder, delete_on_close=False) as tmp:
            tmp.write(raw)
            tmp.flush()
            os.fsync(tmp.fileno())
            try:
                os.link(tmp.name, folder / (digest + ".eml"))
            except FileExistsError:
                pass
        return "OK"

    return receiver


if __name__ == "__main__":
    serve(create_app(), host="127.0.0.1", port=PORT + 100, max_request_body_size=MAX_JSON)
