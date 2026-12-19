import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "examples/outreach.py"
WINDOW = {
    "recipient": "river",
    "channel": "private",
    "opted_in": True,
    "paused": False,
    "now_local": "2026-12-18T09:00:00-07:00",
    "last_chat": "2026-12-18T07:00:00-07:00",
    "last_outreach": "2026-12-17T16:00:00+00:00",
    "answered": True,
    "candidate": {"for": "river", "kind": "follow_up", "detail": "说好等试演结束聊聊"},
}


class Outreach(unittest.TestCase):
    def preview(self, event, *options):
        result = subprocess.run(
            [sys.executable, SCRIPT, *options], input=json.dumps(event),
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["decision"]

    def test_local_morning_at_both_cooldown_limits(self):
        self.assertEqual(self.preview(WINDOW), "consider")

    def test_first_share(self):
        share = dict(WINDOW["candidate"], kind="share", detail="他喜欢猜被雨淋花的字")
        event = dict(WINDOW, candidate=share, last_outreach=None)
        del event["answered"]
        self.assertEqual(self.preview(event), "consider")

    def test_an_unknown_is_not_a_first_contact(self):
        for key in WINDOW:
            with self.subTest(missing=key):
                self.assertEqual(self.preview({k:v for k,v in WINDOW.items() if k != key}), "skip")

    def test_skip_even_with_a_reason(self):
        for key, value in [
            ("recipient", ""), ("channel", "group"), ("opted_in", False), ("paused", True),
            ("paused", "false"), ("opted_in", 1), ("answered", False), ("answered", None),
            ("now_local", "2026-12-18T21:00:00-07:00"), ("now_local", "2026-12-19T08:59:59-07:00"),
            ("now_local", "2026-12-18T12:00:00"), ("last_chat", "unknown"), ("last_chat", None),
            ("last_chat", "2026-12-18T07:00:01-07:00"), ("last_chat", "2026-12-19T00:00:00Z"),
            ("last_outreach", "2026-12-17T16:00:01Z"), ("last_outreach", "2026-12-20T16:00:00Z"),
            ("candidate", None), ("candidate", dict(WINDOW["candidate"], kind="broadcast")),
            ("candidate", dict(WINDOW["candidate"], detail="  ")),
            ("candidate", dict(WINDOW["candidate"], **{"for": "another"})),
        ]:
            with self.subTest(key=key, value=value):
                self.assertEqual(self.preview(dict(WINDOW, **{key: value})), "skip")

    def test_custom_policy(self):
        for option, value in [("--start", "10"), ("--chat-gap", "3"), ("--outreach-gap", "25")]:
            self.assertEqual(self.preview(WINDOW, option, value), "skip")
        self.assertEqual(self.preview(WINDOW, "--end", "9", "--start", "8"), "skip")

    def test_invalid_json_never_produces_a_candidate(self):
        run = subprocess.run([sys.executable, SCRIPT], input="{", capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)["decision"], "skip")
