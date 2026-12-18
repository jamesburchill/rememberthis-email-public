"""Self-contained checks using only temporary workspaces."""

import os, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
import workspace as w
import product as p


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        env = patch.dict(os.environ, {"AI_PROVIDER":"off"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        home = patch.object(w, "HOME", Path(t.name))
        home.start()
        self.addCleanup(home.stop)
        self.key = w.init()
        w.load()
        self.client = w.app.test_client()

    def login(self):
        self.client.get("/login")
        with self.client.session_transaction() as s:
            token = s["csrf"]
        self.assertEqual(
            self.client.post("/login", data=dict(csrf=token, key=self.key)).status_code,
            302,
        )
        self.client.get("/")
        with self.client.session_transaction() as s:
            self.csrf = s["csrf"]

    def test_lock_and_csrf(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(
            self.client.post("/action", data={"op": "delete"}).status_code, 403
        )
        self.login()
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_demo(self):
        with w.db() as c:
            p.demo(c)
        self.login()
        with w.db() as c:
            rows = c.execute("select * from items").fetchall()
            self.assertEqual(len(rows), 4)
            for r in rows:
                self.assertEqual(self.client.get("/item/" + r["id"]).status_code, 200)

    def test_owner_import_delete_and_replay(self):
        self.login()
        for i in range(2):
            self.client.post(
                "/action", data=dict(op="import", csrf=self.csrf, text=w.EXAMPLE)
            )
        with w.db() as c:
            rows = c.execute("select * from items").fetchall()
            self.assertEqual(len(rows), 1)
            key = rows[0]["id"]
        self.assertEqual(w.app.test_client().get("/download/" + key).status_code, 302)
        self.client.post("/action", data=dict(op="delete", id=key, csrf=self.csrf))
        self.assertEqual(self.client.get("/download/" + key).status_code, 404)

    def test_preview_no_network(self):
        with w.db() as c:
            w.queue(c, "a", "b", "c")
        with patch("httpx.post") as call:
            w.deliver()
            call.assert_not_called()

    def test_postmark_retry(self):
        os.environ.update(
            SEND_MAIL="yes",
            MAIL_FROM="a@example.invalid",
            MAIL_TO="b@example.invalid",
            POSTMARK_TOKEN="fixture",
        )
        with w.db() as c:
            w.queue(c, "a", "b", "c")
        with patch("httpx.post") as call:
            call.return_value.status_code = 429
            w.deliver()
            w.deliver()
            self.assertEqual(call.call_count, 1)
            self.assertEqual(
                call.call_args.args[0], "https://api.postmarkapp.com/email"
            )
        with w.db() as c:
            self.assertEqual(c.execute("select attempts from mail").fetchone()[0], 1)

    def test_model_off(self):
        with patch("httpx.post") as call:
            self.assertEqual(w.suggest("q", "text"), {})
            call.assert_not_called()

    def test_workspace_separation(self):
        with w.db() as c:
            p.demo(c)
        self.login()
        with patch.object(w, "HOME", w.HOME / "separate"):
            w.init()
            w.load()
            self.assertEqual(self.client.get("/").status_code, 302)
            with w.db() as c:
                self.assertEqual(
                    c.execute("select count(*) from items").fetchone()[0], 0
                )

    def test_absent_inbox_does_not_stop_scheduling(self):
        os.environ["INBOX"] = str(w.HOME / "does-not-exist")
        with patch.object(p, "tick") as step, self.assertRaises(ValueError):
            w.tick()
        step.assert_called_once()

    def test_demo_cannot_send(self):
        with w.db() as c:
            c.execute("insert into seen values('demo')")
        os.environ["SEND_MAIL"] = "yes"
        with self.assertRaisesRegex(ValueError, "separate real workspace"):
            w.load()

    def test_unsigned_and_wrong_sender(self):
        import signed

        os.environ["ALLOWED_SENDER"] = "owner@example.invalid"
        for sender in ("owner", "stranger"):
            with self.assertRaises(ValueError):
                signed.receive(
                    f"From: {sender}@example.invalid\r\n\r\nTest".encode(),
                    lambda *a, **k: None,
                )

    def test_signed_mail(self):
        import dkim, signed, base64
        from nacl.signing import SigningKey

        os.environ["ALLOWED_SENDER"] = "owner@example.invalid"
        sk = SigningKey.generate()
        dns = lambda *a, **k: (
            b"v=DKIM1; k=ed25519; p=" + base64.b64encode(bytes(sk.verify_key))
        )
        plain = b"From: owner@example.invalid\r\nSubject: Expense\r\n\r\nExample\r\n"
        raw = (
            dkim.sign(
                plain,
                b"test",
                b"example.invalid",
                base64.b64encode(bytes(sk)),
                signature_algorithm=b"ed25519-sha256",
            )
            + plain
        )
        self.assertEqual(signed.receive(raw, dns)[0][0], b"Example")
        with self.assertRaises(ValueError):
            signed.receive(raw + b"altered", dns)

    def test_dst(self):
        for t in ("2030-03-10T02:30", "2030-11-03T01:30"):
            with self.assertRaises(ValueError):
                p.due_datetime(t, "America/Toronto")

    def test_change_text_and_cancel(self):
        with w.db() as c:
            p.demo(c)
            r = c.execute("select * from items where state='Scheduled'").fetchone()
            i = r["id"]
            p.add(c, f"Change text #{i} New title".encode(), "note.txt")
            after = w.record(c, i)
            self.assertEqual(after["due"], r["due"])
            self.assertEqual(after["title"], "New title")
            self.assertIn(b"BEGIN:VEVENT", p.calendar(after))
            p.add(c, f"Cancel #{i}".encode(), "note.txt")
            self.assertEqual(w.record(c, i)["state"], "Cancelled")

    def test_ambiguous(self):
        with w.db() as c:
            p.add(c, b"Pay bill 4/5", "note.txt")
            self.assertEqual(
                c.execute("select state from items").fetchone()[0], "Clarify"
            )

    def test_schedule_once(self):
        with w.db() as c:
            p.save(
                c,
                "Test",
                (w.now() + w.timedelta(hours=2)).isoformat(),
                24,
                b"synthetic",
            )
            p.tick(c)
            p.tick(c)
            self.assertEqual(
                c.execute("select count(*) from mail where id like 'due-%'").fetchone()[
                    0
                ],
                1,
            )

    def test_bad_link(self):
        self.login()
        self.assertEqual(self.client.get("/cancel/bad").status_code, 404)

    def test_unsupported_clock_needs_review(self):
        with w.db() as c:
            p.add(c, b"Renew 2032-05-01 at 3 pm", "event.txt")
            self.assertEqual(
                c.execute("select state from items").fetchone()[0], "Clarify"
            )

    def test_signed_confirmation(self):
        with w.db() as c:
            p.demo(c)
            i = c.execute("select id from items where state='Scheduled'").fetchone()[0]
            url = p.cancel_link(c, i).replace(w.URL, "")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.login()
        self.assertIn(b"Cancel reminder", self.client.get(url).data)
        with w.db() as c:
            self.assertEqual(w.record(c, i)["state"], "Scheduled")
