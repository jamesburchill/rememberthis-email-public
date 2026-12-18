"""Read raw signed mail from a trusted local delivery directory."""

import os
from email import policy
from email.parser import BytesParser
import dkim
from settings import SLUG


def receive(raw, dnsfunc=None, *, recipient=None):
    allowed = os.getenv("ALLOWED_SENDER", "").lower()
    m = BytesParser(policy=policy.default).parsebytes(raw)
    senders = m.get_all("from", [])
    if (
        not allowed
        or len(senders) != 1
        or senders[0].defects
        or len(senders[0].addresses) != 1
        or senders[0].addresses[0].addr_spec.lower() != allowed
    ):
        raise ValueError("Sender not authorized.")
    if recipient is not None:
        targets = m.get_all("to", [])
        if (
            len(targets) != 1
            or targets[0].defects
            or len(targets[0].addresses) != 1
            or targets[0].addresses[0].addr_spec.lower() != recipient
        ):
            raise ValueError("Direct delivery to the configured address is required.")
    d = dkim.DKIM(raw, timeout=3)
    domain = allowed.split("@")[-1].encode()
    for i, h in enumerate(m.get_all("DKIM-Signature", [])[:5]):
        try:
            tags = dkim.parse_tag_value(str(h).encode())
            covered = [x.strip() for x in tags[b"h"].lower().split(b":")]
            if (
                tags[b"d"].lower() != domain
                or b"l" in tags
                or b"from" not in covered
                or (recipient is not None and b"to" not in covered)
            ):
                continue
            if d.verify(idx=i, dnsfunc=dnsfunc or dkim.get_txt):
                break
        except Exception:
            continue
    else:
        raise ValueError("An aligned full-body DKIM signature is required.")
    if SLUG == "rememberthis-email":
        from intelligence import mode

        if mode() != "off":
            from io import BytesIO
            from pypdf import PdfReader

            body = m.get_body(preferencelist=("plain",))
            text = body.get_content().strip() if body else ""
            # Only the signed body can issue an explicit command. Never run commands from attachments.
            from schedule import parse_command

            if parse_command(text):
                return [(text.encode(), "body.txt")]
            pieces = ["Message: " + text]
            for i, a in enumerate(m.iter_attachments()):
                if i >= 8:
                    raise ValueError("Split attachments.")
                suffix = (a.get_filename() or "").lower()
                if suffix.endswith(".txt"):
                    pieces.append(a.get_payload(decode=True).decode("utf-8"))
                if suffix.endswith(".pdf"):
                    try:
                        reader = PdfReader(BytesIO(a.get_payload(decode=True)))
                        if len(reader.pages) > 10:
                            raise ValueError()
                        pieces.extend(
                            page.extract_text() or "" for page in reader.pages
                        )
                    except Exception:
                        raise ValueError(
                            "Provide an unencrypted text PDF up to ten pages."
                        ) from None
            return [("\nAttachment: ".join(pieces).encode(), "body.txt")]
    parts = []
    if SLUG == "bookkeeper-bound":
        for a in m.iter_attachments():
            filename = a.get_filename() or ""
            if filename.lower().endswith((".pdf", ".txt", ".jpg", ".jpeg", ".png")):
                parts.append((a.get_payload(decode=True), filename))
    if not parts:
        body = m.get_body(preferencelist=("plain",))
        if not body:
            raise ValueError("Provide plain text or a supported document.")
        parts = [(body.get_content().strip().encode(), "body.txt")]
    if len(parts) > 12:
        raise ValueError("Split large batches.")
    return parts
