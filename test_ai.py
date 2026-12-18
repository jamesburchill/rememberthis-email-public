"""Synthetic, offline checks for the local and hosted inference contracts."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import workspace as w
import intelligence as ai
import product as p


class Provider(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        self.post = self.enterContext(patch("httpx.post"))
        self.schema = ai.obj(value=ai.TEXT)

    def test_local_default_no_credentials(self):
        os.environ["AI_API_KEY"] = "fake"
        self.post.return_value.json.return_value = {
            "message": {"content": '{"value":"ok"}'}
        }
        self.assertEqual(
            ai.suggest("prompt", "document", schema=self.schema), {"value": "ok"}
        )
        self.assertEqual(self.post.call_args.args[0], "http://127.0.0.1:11434/api/chat")
        self.assertFalse(self.post.call_args.kwargs["headers"])

    def test_no_silent_fallback(self):
        self.post.return_value.json.return_value = {
            "message": {"content": '{"value":3}'}
        }
        with self.assertRaises(ValueError):
            ai.suggest("test", "document", schema=self.schema)
        self.post.assert_called_once()

    def test_two_cloud_choices(self):
        os.environ.update(
            AI_PROVIDER="cloud",
            AI_API_KEY="fake",
            AI_MODEL="vision",
            AI_CHAT_URL="https://test.invalid/v1/chat/completions",
        )
        with self.assertRaises(ValueError):
            ai.suggest("test", "text", schema=self.schema)
        os.environ.update(AI_ALLOW_UPLOAD="yes", AI_CHAT_URL="http://test.invalid/")
        with self.assertRaises(ValueError):
            ai.suggest("test", "text", schema=self.schema)
        self.post.assert_not_called()
        for model in ("model-one", "model-two"):
            url = f"https://{model}.invalid/v1/chat/completions"
            os.environ.update(AI_CHAT_URL=url, AI_MODEL=model)
            self.post.return_value.json.return_value = {
                "choices": [
                    {"finish_reason": "stop", "message": {"content": '{"value":"yes"}'}}
                ]
            }
            self.assertEqual(
                ai.suggest("prompt", "text", [b"png"], schema=self.schema)["value"],
                "yes",
            )
            self.assertEqual(self.post.call_args.args[0], url)
            args = self.post.call_args.kwargs
            self.assertEqual(args["json"]["model"], model)
            self.assertFalse(args["follow_redirects"])
            self.assertIn("image_url", args["json"]["messages"][1]["content"][1])
            self.assertEqual(
                args["json"]["response_format"]["json_schema"]["schema"], self.schema
            )

    def test_cloud_refusal_never_leaks_or_falls_back(self):
        os.environ.update(
            AI_PROVIDER="cloud",
            AI_ALLOW_UPLOAD="yes",
            AI_CHAT_URL="https://provider.invalid/chat",
            AI_MODEL="example",
            AI_API_KEY="synthetic-key",
        )
        self.post.return_value.json.return_value = {
            "choices": [{"finish_reason": "length"}]
        }
        with self.assertRaises(ValueError) as error:
            ai.suggest("test", "private-message", schema=self.schema)
        self.assertNotIn("synthetic-key", str(error.exception))
        self.assertNotIn("private-message", str(error.exception))
        self.post.assert_called_once()

    def test_local_rejects_cloud_weights(self):
        os.environ["OLLAMA_MODEL"] = "example:cloud"
        with self.assertRaises(ValueError):
            ai.suggest("test", "text", schema=self.schema)
        self.post.assert_not_called()


class Logic(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {}, clear=True))
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(w, "HOME", Path(tmp)))
        w.init()
        w.load()
        self.c = self.enterContext(w.db())
        self.enterContext(
            patch("httpx.post", side_effect=AssertionError("Unexpected network call"))
        )

    def add(self, body, *items):
        with patch.object(p, "suggest", return_value={"items": items}):
            p.add(self.c, body.encode(), "message.txt")
        return self.c.execute("select * from items").fetchall()

    def item(self, title, due, lead=None, cutoff=0):
        return dict(
            description=title,
            due=due,
            lead_hours=lead or [],
            cutoff_hours=cutoff,
            context="test",
        )

    def test_deadline_window(self):
        (row,) = self.add(
            "Arrival July 15, 2031 at 14:00. Cancel 48 hours before.",
            self.item("Cancellation", "2031-07-15T14:00", cutoff=48),
        )
        self.assertEqual(
            w.when(row["due"]).strftime("%Y-%m-%d %H:%M"), "2031-07-13 14:00"
        )

    def test_merge_and_conflicts(self):
        a, b = self.add(
            "Registration and payment",
            self.item("Apply", "2031-03-03"),
            self.item("Apply", "2031-03-04"),
            self.item("Pay", "2031-04-01", [48]),
            self.item("Pay", "2031-04-01", [24]),
        )
        self.assertEqual(a["state"], "Clarify")
        self.assertEqual(json.loads(b["extra"])["leads"], [24, 48])

    def test_multiple_alerts(self):
        from datetime import timedelta

        clock = w.now()
        p.save(
            self.c, "test", (clock + timedelta(hours=36)).isoformat(), [24, 48], b"note"
        )
        p.tick(self.c)
        p.tick(self.c)
        self.assertEqual(
            self.c.execute(
                "select count(*) from mail where id like 'due-%'"
            ).fetchone()[0],
            1,
        )
        with patch.object(p, "now", return_value=clock + timedelta(hours=15)):
            p.tick(self.c)
        self.assertEqual(
            self.c.execute(
                "select count(*) from mail where id like 'due-%'"
            ).fetchone()[0],
            2,
        )
