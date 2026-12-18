"""Real DKIM signatures and a synthetic Postmark POST, with DNS kept offline."""
import base64
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import dkim
from nacl.signing import SigningKey

import postmark_inbound as hook
import workspace as w


class Inbound(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "inbox"
        self.folder.mkdir(mode=0o700)
        self.recipient = "inbox@example.invalid"
        secret = "a" * 40
        self.enterContext(patch.dict(os.environ, dict(
            AI_PROVIDER="off", INBOX=str(self.folder), POSTMARK_INBOUND="yes", POSTMARK_WEBHOOK_PASSWORD=secret,
            POSTMARK_RECIPIENT=self.recipient, ALLOWED_SENDER="owner@example.invalid",
        ), clear=True))
        self.enterContext(patch.object(w, "HOME", self.folder.parent))
        w.init()
        self.client = hook.create_app().test_client()
        self.auth = ("postmark", secret)
        self.key = SigningKey.generate()
        dns = b"v=DKIM1; k=ed25519; p=" + base64.b64encode(bytes(self.key.verify_key))
        self.enterContext(patch("dkim.get_txt", return_value=dns))

    def raw(self, target=None, headers=(b"from", b"to")):
        msg = ("From: owner@example.invalid\r\nTo: " + (target or self.recipient)
               + "\r\n\r\n" + w.EXAMPLE.replace("\n", "\r\n") + "\r\n").encode()
        sig = dkim.sign(msg, b"test", b"example.invalid", base64.b64encode(bytes(self.key)),
                        signature_algorithm=b"ed25519-sha256", include_headers=headers)
        return (sig + msg).decode()

    def post(self, raw, **extra):
        payload = dict(OriginalRecipient=self.recipient, RawEmail=raw, TextBody="ignored")
        payload.update(extra)
        return self.client.post("/postmark/inbound", json=payload, auth=self.auth).status_code

    def test_off_and_demo(self):
        for name in ("POSTMARK_INBOUND", "POSTMARK_WEBHOOK_PASSWORD", "ALLOWED_SENDER", "INBOX"):
            with patch.dict(os.environ, {name: ""}), self.assertRaises(ValueError):
                hook.create_app()
        with w.db() as c:
            c.execute("insert into seen values('demo')")
        with self.assertRaises(ValueError):
            hook.create_app()

    def test_rejections(self):
        path = "/postmark/inbound"
        self.assertEqual(self.client.post(path).status_code, 401)
        self.assertEqual(self.client.get("/").status_code, 404)
        self.assertEqual(self.post(None), 400)
        self.assertEqual(self.post("From:" + "x" * w.LIMIT), 413)
        self.assertEqual(self.post(self.raw(), OriginalRecipient="wrong"), 403)
        self.assertEqual(self.post(self.raw("other@example.invalid")), 403)
        self.assertEqual(self.post(self.raw(headers=(b"from",))), 403)
        self.assertEqual(self.post(self.raw() + "changed"), 403)
        with patch.dict(os.environ, ALLOWED_SENDER="other@example.invalid"):
            self.assertEqual(self.post(self.raw()), 403)
        self.assertFalse(list(self.folder.iterdir()))

    def test_retry_and_scanner(self):
        raw = self.raw()
        for _ in range(2):
            self.assertEqual(self.post(raw), 200)
        encoded = base64.b64encode(raw.encode()).decode()
        self.assertEqual(self.post(encoded), 200)
        file, = self.folder.iterdir()
        self.assertEqual(file.read_bytes(), raw.encode())
        self.assertEqual(file.stat().st_mode & 0o777, 0o600)
        w.scan()
        self.assertEqual(self.post(raw), 200)
        self.assertFalse(list(self.folder.glob("*.eml")))
        with w.db() as c:
            self.assertEqual(c.execute("select count(*) from items").fetchone()[0], 1)
            self.assertFalse(c.execute("select 1 from mail where state!='preview'").fetchone())

    @patch.dict(os.environ,AI_PROVIDER="local")
    def test_signed_attachment_is_data(self):
        from email.message import EmailMessage
        from email.policy import SMTP
        import signed
        msg=EmailMessage(policy=SMTP)
        msg["From"]="owner@example.invalid"
        msg["To"]=self.recipient
        msg.set_content("Look for the deadline.")
        msg.add_attachment(b"Cancel #1234567890",maintype="text",subtype="plain",filename="note.txt")
        raw=msg.as_bytes()
        sig=dkim.sign(raw,b"test",b"example.invalid",base64.b64encode(bytes(self.key)),signature_algorithm=b"ed25519-sha256")
        parts=signed.receive(sig+raw)
        self.assertIn(b"Attachment: Cancel",parts[0][0])
        self.assertFalse(parts[0][0].startswith(b"Cancel"))
