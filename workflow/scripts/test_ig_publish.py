"""Offline tests for ig_publish.py. No test touches the network: requests.Session is replaced by a fake.

    %LOCALAPPDATA%\\nokkomo-workflow\\venv\\Scripts\\python.exe -m unittest -v test_ig_publish
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import socket
import struct
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from unittest import mock
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ig_publish  # noqa: E402
import requests  # noqa: E402

TOKEN = "IGAAtestTOKEN0123456789abcdefghijSECRETzz"
NEW_TOKEN = "IGAAfreshTOKEN9876543210zyxwvutsrqNEWtok"
APP_ID = "123456789012345"
APP_SECRET = "appSECRETabcdef0123456789xyz"
UID = "17841400000000001"
PAGE_ID = "100200300400500"
USERNAME = "smokingpenguin23"
CID = "18000000000000099"
MID = "18111111111111122"
GRAPH = "https://graph.instagram.com/v26.0"
RUPLOAD = "https://rupload.facebook.com/ig-api-upload/v26.0"

PROBE_9x16 = {
    "streams": [
        {"codec_type": "video", "codec_name": "h264", "width": 1080, "height": 1920, "avg_frame_rate": "60/1",
         "sample_aspect_ratio": "1:1", "bit_rate": "6000000"},
        {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000"},
    ],
    "format": {"duration": "9.000000", "bit_rate": "7100000"},
}


def probe(**changes) -> Dict[str, Any]:
    data = json.loads(json.dumps(PROBE_9x16))
    data["streams"][0].update(changes.pop("video", {}))
    data["format"].update(changes.pop("format", {}))
    return data


def mp4_bytes(moov_first: bool = True, payload: int = 4096) -> bytes:
    def box(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I4s", 8 + len(body), kind) + body
    ftyp = box(b"ftyp", b"isom\x00\x00\x02\x00isomiso2avc1mp41")
    moov = box(b"moov", b"\x00" * 32)
    mdat = box(b"mdat", bytes(range(256)) * (payload // 256))
    return ftyp + (moov + mdat if moov_first else mdat + moov)


class FakeResponse:
    def __init__(self, status: int = 200, payload: Any = None, headers: Optional[Dict[str, str]] = None):
        self.status_code = status
        self._payload = payload
        self.headers = headers or {}
        self.text = json.dumps(payload) if payload is not None else ""

    def json(self):
        if self._payload is None:
            raise ValueError("no JSON")
        return self._payload


class Call:
    def __init__(self, method, url, params, data, headers):
        self.method, self.url, self.params, self.data, self.headers = method, url, params, data, headers
        parts = urlsplit(url)
        self.host, self.path = parts.hostname, parts.path

    def __repr__(self):
        return f"{self.method} {self.url} {self.params or ''}"


class FakeSession:
    """Routes each request to a handler; records every call (bodies of file uploads are read out)."""

    def __init__(self, handler: Callable[[Call], Any]):
        self.handler = handler
        self.calls: List[Call] = []

    def request(self, method, url, params=None, data=None, headers=None, timeout=None):
        body = data.read() if hasattr(data, "read") else data
        call = Call(method, url, dict(params) if params else None, body, dict(headers or {}))
        self.calls.append(call)
        out = self.handler(call)
        if isinstance(out, BaseException):
            raise out
        return out

    def close(self):
        pass


class Api:
    """Scriptable fake of the Instagram endpoints used by ig_publish."""

    def __init__(self, username=USERNAME, statuses=("IN_PROGRESS", "FINISHED"), **overrides):
        self.username = username
        self.statuses = list(statuses)
        self.overrides = overrides  # key -> FakeResponse | Exception | list of them (consumed in order)

    def _override(self, key):
        val = self.overrides.get(key)
        if isinstance(val, list):
            return val.pop(0) if val else None
        return val

    def __call__(self, call: Call):
        token_reply = FakeResponse(200, {"access_token": NEW_TOKEN, "token_type": "bearer", "expires_in": 5183944})
        if call.host == "rupload.facebook.com":
            key = "upload"
            default = FakeResponse(200, {"success": True, "message": "Upload successful."})
        elif call.path == "/refresh_access_token":
            key, default = "refresh", token_reply
        elif call.path.endswith("/oauth/access_token"):
            key, default = "exchange", token_reply
        elif call.path.endswith("/debug_token"):
            key, default = "debug", FakeResponse(200, {"data": {
                "type": "USER", "is_valid": True, "app_id": APP_ID, "expires_at": int(time.time()) + 50 * 86400,
                "scopes": ["instagram_basic", "instagram_content_publish", "pages_read_engagement", "pages_show_list"]}})
        elif call.path.endswith("/me/permissions"):
            key, default = "permissions", FakeResponse(200, {"data": [
                {"permission": p, "status": "granted"} for p in
                ("instagram_basic", "instagram_content_publish", "pages_read_engagement", "pages_show_list")]})
        elif call.path.endswith("/me/accounts"):
            key, default = "accounts", FakeResponse(200, {"data": [
                {"id": "999", "name": "Old page"},
                {"id": PAGE_ID, "name": "Nokkomo Noki", "instagram_business_account": {"id": UID, "username": self.username}}]})
        elif call.method == "GET" and call.path.endswith(f"/{UID}"):
            key, default = "ig_user", FakeResponse(200, {"id": UID, "username": self.username})
        elif call.method == "GET" and call.path.endswith("/me"):
            key, default = "me", FakeResponse(200, {"user_id": UID, "username": self.username,
                                                    "account_type": "BUSINESS", "id": "990001"})
        elif call.path.endswith("/content_publishing_limit"):
            key, default = "limit", FakeResponse(200, {"data": [{"quota_usage": 2, "config": {
                "quota_total": 100, "quota_duration": 86400}}]})
        elif call.method == "POST" and call.path.endswith(f"/{UID}/media"):
            key, default = "create", FakeResponse(200, {"id": CID, "uri": f"{RUPLOAD}/{CID}"})
        elif call.method == "GET" and call.path.endswith(f"/{CID}"):
            key = "status"
            code = self.statuses.pop(0) if len(self.statuses) > 1 else self.statuses[0]
            default = FakeResponse(200, {"id": CID, "status_code": code, "status": code.title()})
        elif call.method == "POST" and call.path.endswith("/media_publish"):
            key, default = "publish", FakeResponse(200, {"id": MID})
        elif call.method == "GET" and call.path.endswith(f"/{MID}/collaborators"):
            key, default = "collaborators", FakeResponse(200, {"data": [
                {"id": "1", "username": "nokkomomints", "invite_status": "Pending"}]})
        elif call.method == "GET" and call.path.endswith(f"/{MID}"):
            key, default = "media", FakeResponse(200, {"id": MID, "permalink": "https://www.instagram.com/reel/ABC123/",
                                                       "shortcode": "ABC123", "timestamp": "2026-10-24T22:00:00+0000"})
        elif call.method == "GET" and call.path.endswith(f"/{UID}/media"):
            key, default = "recent", FakeResponse(200, {"data": []})
        else:
            raise AssertionError(f"unexpected request {call}")
        override = self._override(key)
        return override if override is not None else default


class FakeClock:
    def __init__(self):
        self.now = 1000.0
        self.slept: List[float] = []

    def sleep(self, s):
        self.slept.append(s)
        self.now += s

    def monotonic(self):
        return self.now


class Base(unittest.TestCase):
    login = "instagram"  # the original suite exercises the Instagram Login variant

    def write_env(self, *lines, user_id=True, login=None):
        body = [f"IG_LOGIN={login or self.login}", f"IG_ACCESS_TOKEN={TOKEN}"] + ([f"IG_USER_ID={UID}"] if user_id else [])
        self.env_file.write_text("\n".join(body + list(lines)) + "\n", encoding="utf-8")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.video = self.dir / "clip.mp4"
        self.video.write_bytes(mp4_bytes())
        self.env_file = self.dir / "instagram.env"
        self.write_env()
        self.result_path = self.dir / "out" / "result.json"
        self.clock = FakeClock()
        clean_env = {k: v for k, v in os.environ.items() if not k.startswith("IG_") and k != "FFPROBE"}
        for p in (mock.patch.dict(os.environ, clean_env, clear=True),
                  mock.patch.object(ig_publish, "_sleep", self.clock.sleep),
                  mock.patch.object(ig_publish, "_monotonic", self.clock.monotonic),
                  mock.patch.object(ig_publish, "run_ffprobe", return_value=(PROBE_9x16, "ffprobe"))):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def argv(self, *extra, video=True, expect=True, collab=True):
        args = [str(self.video)] if video else []
        args += ["--env-file", str(self.env_file), "--result-json", str(self.result_path)]
        if expect:
            args += ["--expect-username", USERNAME]
        if collab:
            args += ["--collaborator", "nokkomomints"]
        return args + list(extra)

    def run_main(self, argv, api: Optional[Api] = None):
        self.session = FakeSession(api or Api())
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(ig_publish.requests, "Session", return_value=self.session), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ig_publish.main(argv)
        self.stdout, self.stderr = out.getvalue(), err.getvalue()
        self.result = json.loads(self.stdout)
        self.file_result = json.loads(self.result_path.read_text(encoding="utf-8")) if self.result_path.exists() else None
        return code

    def writes(self):
        return [c for c in self.session.calls if c.method != "GET"]

    def assert_no_token_leak(self):
        blobs = [self.stdout, self.stderr, self.result_path.read_text(encoding="utf-8") if self.result_path.exists() else ""]
        for blob in blobs:
            for secret in (TOKEN, NEW_TOKEN, APP_SECRET):
                self.assertNotIn(secret, blob)
                self.assertNotIn(secret[6:24], blob)


class HappyPath(Base):
    def test_full_sequence_order_params_and_headers(self):
        code = self.run_main(self.argv("--caption", "gym day #noki"))
        self.assertEqual(code, 0, self.stderr)
        calls = self.session.calls
        self.assertEqual([(c.method, c.host, c.path) for c in calls], [
            ("GET", "graph.instagram.com", "/v26.0/me"),
            ("GET", "graph.instagram.com", f"/v26.0/{UID}/content_publishing_limit"),
            ("POST", "graph.instagram.com", f"/v26.0/{UID}/media"),
            ("POST", "rupload.facebook.com", f"/ig-api-upload/v26.0/{CID}"),
            ("GET", "graph.instagram.com", f"/v26.0/{CID}"),
            ("GET", "graph.instagram.com", f"/v26.0/{CID}"),
            ("POST", "graph.instagram.com", f"/v26.0/{UID}/media_publish"),
            ("GET", "graph.instagram.com", f"/v26.0/{MID}"),
            ("GET", "graph.instagram.com", f"/v26.0/{MID}/collaborators"),
        ])
        me, limit, create, upload, st1, st2, publish, media, collab = calls
        self.assertEqual(me.params, {"fields": "user_id,username,account_type"})
        self.assertEqual(limit.params, {"fields": "config,quota_usage"})
        self.assertEqual(create.data, {"media_type": "REELS", "upload_type": "resumable", "share_to_feed": "true",
                                       "caption": "gym day #noki", "collaborators": '["nokkomomints"]'})
        self.assertEqual(st1.params, {"fields": "status_code,status"})
        self.assertEqual(publish.data, {"creation_id": CID})
        self.assertEqual(media.params, {"fields": "id,permalink,shortcode,timestamp"})
        # auth: Bearer header on graph, OAuth header on rupload, never in a URL or query string
        for c in calls:
            self.assertNotIn("access_token", c.url)
            self.assertNotIn("access_token", c.params or {})
            if c.host == "graph.instagram.com":
                self.assertEqual(c.headers["Authorization"], f"Bearer {TOKEN}")
        size = self.video.stat().st_size
        self.assertEqual(upload.headers["Authorization"], f"OAuth {TOKEN}")
        self.assertEqual(upload.headers["offset"], "0")
        self.assertEqual(upload.headers["file_size"], str(size))
        self.assertEqual(upload.data, self.video.read_bytes())
        # result
        r = self.result
        self.assertTrue(r["ok"] and r["published"])
        self.assertFalse(r["retry_safe"])
        self.assertEqual((r["username"], r["container_id"], r["media_id"]), (USERNAME, CID, MID))
        self.assertEqual(r["permalink"], "https://www.instagram.com/reel/ABC123/")
        self.assertEqual(r["collaborators"], ["nokkomomints"])
        self.assertEqual(r["collaborators_status"], "invited")
        self.assertEqual(r["caption"], "gym day #noki")
        self.assertEqual(r["exit_code"], 0)
        self.assertEqual(self.file_result, r)
        self.assert_no_token_leak()

    def test_no_share_to_feed_thumb_offset_and_ai_flag(self):
        code = self.run_main(self.argv("--no-share-to-feed", "--thumb-offset", "1500", "--ai-generated", collab=False))
        self.assertEqual(code, 0, self.stderr)
        create = next(c for c in self.session.calls if c.path.endswith(f"/{UID}/media"))
        self.assertEqual(create.data, {"media_type": "REELS", "upload_type": "resumable", "share_to_feed": "false",
                                       "thumb_offset": "1500", "is_ai_generated": "true"})
        self.assertFalse(any(c.path.endswith("/collaborators") for c in self.session.calls))
        self.assertEqual(self.result["collaborators_status"], "not_requested")

    def test_video_url_fallback_skips_upload(self):
        code = self.run_main(self.argv("--video-url", "https://cdn.example.com/clip.mp4"))
        self.assertEqual(code, 0, self.stderr)
        self.assertFalse(any(c.host == "rupload.facebook.com" for c in self.session.calls))
        create = next(c for c in self.session.calls if c.path.endswith(f"/{UID}/media"))
        self.assertEqual(create.data["video_url"], "https://cdn.example.com/clip.mp4")
        self.assertNotIn("upload_type", create.data)

    def test_me_response_wrapped_in_data_list(self):
        api = Api(me=FakeResponse(200, {"data": [{"user_id": UID, "username": USERNAME, "account_type": "MEDIA_CREATOR"}]}))
        self.assertEqual(self.run_main(self.argv(), api), 0, self.stderr)
        self.assertEqual(self.result["account_type"], "MEDIA_CREATOR")


class Safety(Base):
    def test_username_mismatch_aborts_before_any_write(self):
        code = self.run_main(self.argv(), Api(username="someoneelse"))
        self.assertEqual(code, 1)
        self.assertEqual([(c.method, c.path) for c in self.session.calls], [("GET", "/v26.0/me")])
        self.assertEqual(self.writes(), [])
        self.assertFalse(self.result["ok"])
        self.assertFalse(self.result["published"])
        self.assertTrue(self.result["retry_safe"])
        self.assertIn("@someoneelse", self.result["error"])
        self.assertEqual(self.file_result["ok"], False)

    def test_username_match_is_case_insensitive_and_ignores_at(self):
        argv = self.argv(expect=False) + ["--expect-username", "@SmokingPenguin23"]
        self.assertEqual(self.run_main(argv), 0, self.stderr)

    def test_user_id_mismatch_aborts_before_any_write(self):
        self.write_env("IG_USER_ID=17841499999999999", user_id=False)
        self.assertEqual(self.run_main(self.argv()), 1)
        self.assertEqual(self.writes(), [])
        self.assertIn("does not match", self.result["error"])

    def test_publishing_limit_used_up_aborts_before_any_write(self):
        api = Api(limit=FakeResponse(200, {"data": [{"quota_usage": 100, "config": {"quota_total": 100}}]}))
        self.assertEqual(self.run_main(self.argv(), api), 1)
        self.assertEqual(self.writes(), [])
        self.assertIn("limit is used up", self.result["error"])

    def test_publish_requires_expect_username(self):
        self.assertEqual(self.run_main(self.argv(expect=False)), 2)
        self.assertEqual(self.session.calls, [])
        self.assertIn("--expect-username", self.result["error"])

    def test_upload_uri_on_unexpected_host_is_ignored(self):
        api = Api(create=FakeResponse(200, {"id": CID, "uri": "https://evil.example.com/steal"}))
        self.assertEqual(self.run_main(self.argv(), api), 0, self.stderr)
        self.assertFalse(any(c.host == "evil.example.com" for c in self.session.calls))
        upload = next(c for c in self.session.calls if c.host == "rupload.facebook.com")
        self.assertEqual(upload.url, f"{RUPLOAD}/{CID}")
        self.assertTrue(any("unexpected host" in w for w in self.result["warnings"]))


class ContainerFailures(Base):
    def test_container_error_status_surfaces_message(self):
        api = Api(statuses=["IN_PROGRESS", "ERROR"], status=[None, FakeResponse(200, {
            "id": CID, "status_code": "ERROR", "status": "Error: Media upload has failed with error code 2207026"})])
        code = self.run_main(self.argv(), api)
        self.assertEqual(code, 1)
        self.assertIn("2207026", self.result["error"])
        self.assertIn("Unsupported video format", self.result["error"])
        self.assertIn("2207026", self.stderr)
        self.assertFalse(any(c.path.endswith("/media_publish") for c in self.session.calls))
        self.assertFalse(self.result["published"])
        self.assertTrue(self.result["retry_safe"])
        self.assertEqual(self.result["container_id"], CID)

    def test_container_expired(self):
        code = self.run_main(self.argv(), Api(statuses=["EXPIRED"]))
        self.assertEqual(code, 1)
        self.assertIn("EXPIRED", self.result["error"])

    def test_polling_times_out(self):
        code = self.run_main(self.argv("--poll-timeout", "120", "--poll-interval", "10"), Api(statuses=["IN_PROGRESS"]))
        self.assertEqual(code, 1)
        self.assertIn("timed out after 120s", self.result["error"])
        self.assertLessEqual(sum(self.clock.slept), 121)
        self.assertFalse(any(c.path.endswith("/media_publish") for c in self.session.calls))

    def test_polling_backs_off(self):
        api = Api(statuses=["IN_PROGRESS"] * 5 + ["FINISHED"])
        self.assertEqual(self.run_main(self.argv("--poll-interval", "10"), api), 0, self.stderr)
        self.assertEqual(self.clock.slept[:4], [10, 15, 22.5, 30])

    def test_collaborators_rejected_by_api_fails_loudly(self):
        err = FakeResponse(400, {"error": {"message": "(#100) Invalid parameter", "type": "OAuthException",
                                           "code": 100, "error_user_msg": "collaborators is not supported"}})
        code = self.run_main(self.argv(), Api(create=err))
        self.assertEqual(code, 1)
        self.assertIn("collaborators", self.result["error"])
        self.assertIn("Facebook Login", self.result["error"])
        self.assertEqual([c.method for c in self.session.calls], ["GET", "GET", "POST"])
        self.assertFalse(self.result["published"])

    def test_resumable_rejected_points_to_video_url(self):
        err = FakeResponse(400, {"error": {"message": "Invalid parameter upload_type", "code": 100}})
        self.assertEqual(self.run_main(self.argv(collab=False), Api(create=err)), 1)
        self.assertIn("--video-url", self.result["error"])

    def test_upload_failure_message(self):
        bad = FakeResponse(400, {"debug_info": {"retriable": False, "type": "ProcessingFailedError",
                                                "message": "{\"success\":false,\"error\":{\"message\":\"unauthorized user request\"}}"}})
        self.assertEqual(self.run_main(self.argv(), Api(upload=bad)), 1)
        self.assertIn("unauthorized user request", self.result["error"])
        self.assertFalse(any(c.path.endswith("/media_publish") for c in self.session.calls))


class Retries(Base):
    def test_transient_errors_are_retried(self):
        api = Api(create=[FakeResponse(503, {"error": {"message": "Service unavailable", "code": 2, "is_transient": True}}), None],
                  upload=[requests.exceptions.ConnectionError("reset"), None],
                  status=[FakeResponse(500, {"error": {"message": "oops", "code": 1}}), None])
        self.assertEqual(self.run_main(self.argv(), api), 0, self.stderr)
        self.assertEqual(sum(1 for c in self.session.calls if c.path.endswith(f"/{UID}/media")), 2)
        self.assertEqual(sum(1 for c in self.session.calls if c.host == "rupload.facebook.com"), 2)
        upload_bodies = [c.data for c in self.session.calls if c.host == "rupload.facebook.com"]
        self.assertTrue(all(b == self.video.read_bytes() for b in upload_bodies))

    def test_permanent_error_is_not_retried(self):
        err = FakeResponse(400, {"error": {"message": "Invalid OAuth access token", "code": 190}})
        self.assertEqual(self.run_main(self.argv(), Api(me=err)), 1)
        self.assertEqual(len(self.session.calls), 1)
        self.assertIn("expired", self.result["error"].lower())

    def test_retries_give_up_after_max(self):
        err = FakeResponse(503, {"error": {"message": "down", "code": 2}})
        self.assertEqual(self.run_main(self.argv("--max-retries", "2"), Api(me=[err, err, err, err])), 1)
        self.assertEqual(len(self.session.calls), 3)

    def test_ambiguous_publish_is_not_blindly_retried_and_is_recovered(self):
        recent = FakeResponse(200, {"data": [{"id": MID, "permalink": "https://www.instagram.com/reel/ABC123/",
                                              "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+0000", time.gmtime())}]})
        api = Api(statuses=["IN_PROGRESS", "FINISHED", "PUBLISHED"], publish=requests.exceptions.ReadTimeout("slow"),
                  recent=recent)
        code = self.run_main(self.argv(), api)
        self.assertEqual(code, 0, self.stderr)
        self.assertEqual(sum(1 for c in self.session.calls if c.path.endswith("/media_publish")), 1)
        self.assertEqual(self.result["media_id"], MID)
        self.assertTrue(any("recovered" in w for w in self.result["warnings"]))

    def test_ambiguous_publish_with_unknown_outcome_exits_4(self):
        api = Api(statuses=["FINISHED", "IN_PROGRESS"], publish=FakeResponse(500, {"error": {"message": "boom", "code": 1}}))
        code = self.run_main(self.argv(), api)
        self.assertEqual(code, 4)
        self.assertEqual(sum(1 for c in self.session.calls if c.path.endswith("/media_publish")), 1)
        self.assertFalse(self.result["retry_safe"])
        self.assertIn("UNKNOWN", self.result["error"])

    def test_ambiguous_publish_retried_only_after_two_finished_readings(self):
        api = Api(statuses=["FINISHED"], publish=[FakeResponse(502, {"error": {"message": "bad gateway"}}), None])
        self.assertEqual(self.run_main(self.argv(), api), 0, self.stderr)
        self.assertEqual(sum(1 for c in self.session.calls if c.path.endswith("/media_publish")), 2)

    def test_definite_publish_rejection_is_retry_safe(self):
        err = FakeResponse(400, {"error": {"message": "You reached maximum number of posts", "code": 9,
                                           "error_subcode": 2207042}})
        self.assertEqual(self.run_main(self.argv(), Api(publish=err)), 1)
        self.assertTrue(self.result["retry_safe"])
        self.assertFalse(self.result["published"])


class PublishedWithIssues(Base):
    def test_collaborator_missing_after_publish_exits_3(self):
        api = Api(collaborators=FakeResponse(200, {"data": []}))
        code = self.run_main(self.argv(), api)
        self.assertEqual(code, 3)
        r = self.result
        self.assertTrue(r["published"])
        self.assertFalse(r["ok"])
        self.assertFalse(r["retry_safe"])
        self.assertEqual(r["collaborators_status"], "missing")
        self.assertIn("@nokkomomints", r["error"])

    def test_collaborator_edge_unsupported_exits_3_unverified(self):
        api = Api(collaborators=FakeResponse(400, {"error": {"message": "Unsupported get request", "code": 100}}))
        self.assertEqual(self.run_main(self.argv(), api), 3)
        self.assertEqual(self.result["collaborators_status"], "unverified")

    def test_permalink_unreadable_exits_3(self):
        api = Api(media=FakeResponse(400, {"error": {"message": "nope", "code": 100}}))
        self.assertEqual(self.run_main(self.argv(collab=False), api), 3)
        self.assertEqual(self.result["media_id"], MID)
        self.assertIsNone(self.result["permalink"])

    def test_config_issue_reported(self):
        api = Api(publish=FakeResponse(200, {"id": MID, "config_issue": "CAPTION_NOT_ATTACHED"}))
        self.assertEqual(self.run_main(self.argv("--caption", "hi", collab=False), api), 3)
        self.assertIn("CAPTION_NOT_ATTACHED", self.result["error"])


class DryRunAndVerify(Base):
    def test_dry_run_makes_zero_network_calls(self):
        boom = AssertionError("network used in dry run")
        with mock.patch.object(ig_publish.requests, "Session", side_effect=boom) as sess, \
                mock.patch.object(ig_publish.requests, "request", side_effect=boom) as req, \
                mock.patch.object(socket, "socket", side_effect=boom), \
                mock.patch.object(socket, "create_connection", side_effect=boom), \
                mock.patch.object(socket, "getaddrinfo", side_effect=boom):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = ig_publish.main(self.argv("--dry-run", "--caption", "gym day"))
        self.assertEqual(code, 0, err.getvalue())
        sess.assert_not_called()
        req.assert_not_called()
        result = json.loads(out.getvalue())
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "dry-run")
        plan = result["planned_requests"]
        self.assertEqual([(s["method"], urlsplit(s["url"]).path) for s in plan], [
            ("GET", "/v26.0/me"), ("GET", f"/v26.0/{UID}/content_publishing_limit"), ("POST", f"/v26.0/{UID}/media"),
            ("POST", "/ig-api-upload/v26.0/<CONTAINER_ID>"), ("GET", "/v26.0/<CONTAINER_ID>"),
            ("POST", f"/v26.0/{UID}/media_publish"), ("GET", "/v26.0/<MEDIA_ID>"),
            ("GET", "/v26.0/<MEDIA_ID>/collaborators")])
        self.assertEqual(plan[2]["form"]["collaborators"], '["nokkomomints"]')
        self.assertEqual(plan[3]["headers"]["file_size"], str(self.video.stat().st_size))
        self.assertIn("DRY RUN", err.getvalue())
        self.assertNotIn(TOKEN, out.getvalue() + err.getvalue())
        self.assertIn(ig_publish.mask_token(TOKEN), err.getvalue())

    def test_dry_run_works_without_requests_installed(self):
        with mock.patch.object(ig_publish, "requests", None):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                code = ig_publish.main(self.argv("--dry-run"))
        self.assertEqual(code, 0)

    def test_dry_run_flags_missing_expect_username(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = ig_publish.main(self.argv("--dry-run", expect=False))
        self.assertEqual(code, 2)
        self.assertIn("planned_requests", json.loads(out.getvalue()))

    def test_verify_only_makes_only_get_calls(self):
        code = self.run_main(self.argv("--verify-only", video=False, collab=False))
        self.assertEqual(code, 0, self.stderr)
        self.assertEqual([(c.method, c.path) for c in self.session.calls],
                         [("GET", "/v26.0/me"), ("GET", f"/v26.0/{UID}/content_publishing_limit")])
        self.assertEqual(self.result["publishing_limit"], {"quota_usage": 2, "quota_total": 100, "quota_duration": 86400})
        self.assertEqual(self.result["username"], USERNAME)

    def test_verify_only_without_user_id_reports_it(self):
        self.write_env(user_id=False)
        code = self.run_main(self.argv("--verify-only", video=False, collab=False, expect=False))
        self.assertEqual(code, 1, self.stderr)  # setup is incomplete, so verification fails, with the fix
        self.assertIn(f"IG_USER_ID={UID}", self.stderr)
        self.assertEqual(self.writes(), [])

    def test_verify_only_mismatch_fails(self):
        self.assertEqual(self.run_main(self.argv("--verify-only", video=False), Api(username="other")), 1)


class TokenMasking(Base):
    def test_token_masked_even_when_api_echoes_it(self):
        err = FakeResponse(400, {"error": {"message": f"Invalid OAuth access token - Cannot parse access token {TOKEN}",
                                           "code": 190}})
        self.assertEqual(self.run_main(self.argv(), Api(me=err)), 1)
        self.assert_no_token_leak()
        self.assertIn(ig_publish.mask_token(TOKEN), self.result["error"])

    def test_mask_format(self):
        self.assertEqual(ig_publish.mask_token(TOKEN), f"IGAA...{TOKEN[-4:]}")
        self.assertEqual(ig_publish.mask_token("short"), "****")
        self.assertEqual(ig_publish.mask_token(None), "<missing>")

    def test_unexpected_exception_is_redacted(self):
        with mock.patch.object(ig_publish, "get_me", side_effect=RuntimeError(f"bug with {TOKEN}")):
            self.assertEqual(self.run_main(self.argv()), 1)
        self.assert_no_token_leak()


class ConfigLoading(Base):
    def test_env_file_parsing(self):
        self.env_file.write_text(f"# comment\nexport IG_ACCESS_TOKEN=\"{TOKEN}\"\n\nIG_USER_ID = {UID}  # main\n"
                                 "IG_API_VERSION='v25.0'\n", encoding="utf-8")
        cfg = ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.assertEqual((cfg.token, cfg.user_id, cfg.api_version), (TOKEN, UID, "v25.0"))

    def test_env_vars_override_file(self):
        other = "IGAAoverrideTOKEN9876543210zyxwvutsr"
        with mock.patch.dict(os.environ, {"IG_ACCESS_TOKEN": other, "IG_API_VERSION": "v27.0"}):
            cfg = ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.assertEqual((cfg.token, cfg.user_id, cfg.api_version), (other, UID, "v27.0"))
        self.assertIn("environment variable", cfg.sources["IG_ACCESS_TOKEN"])
        self.assertIn("env file", cfg.sources["IG_USER_ID"])

    def test_default_env_file_under_userprofile(self):
        with mock.patch.dict(os.environ, {"USERPROFILE": r"C:\Users\Someone"}):
            self.assertEqual(ig_publish.default_env_file(), Path(r"C:\Users\Someone") / ".nokkomo" / "instagram.env")

    def test_env_vars_alone_work_without_file(self):
        with mock.patch.dict(os.environ, {"USERPROFILE": str(self.dir / "nobody"), "IG_ACCESS_TOKEN": TOKEN,
                                          "IG_USER_ID": UID}):
            cfg = ig_publish.load_config(None, require_user_id=True)
        self.assertFalse(cfg.env_file_found)
        self.assertEqual(cfg.api_version, "v26.0")

    def test_missing_token_and_bad_values(self):
        self.env_file.write_text(f"IG_USER_ID={UID}\n", encoding="utf-8")
        with self.assertRaises(ig_publish.ConfigError):
            ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.env_file.write_text(f"IG_ACCESS_TOKEN={TOKEN}\nIG_USER_ID=@me\n", encoding="utf-8")
        with self.assertRaises(ig_publish.ConfigError):
            ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.env_file.write_text(f"IG_ACCESS_TOKEN={TOKEN}\n", encoding="utf-8")
        with self.assertRaises(ig_publish.ConfigError):
            ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.env_file.write_text(f"IG_ACCESS_TOKEN={TOKEN}\nIG_USER_ID={UID}\nIG_API_VERSION=26\n", encoding="utf-8")
        with self.assertRaises(ig_publish.ConfigError):
            ig_publish.load_config(str(self.env_file), require_user_id=True)

    def test_malformed_line_does_not_echo_token(self):
        self.env_file.write_text(f"{TOKEN}\n", encoding="utf-8")
        with self.assertRaises(ig_publish.ConfigError) as ctx:
            ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.assertNotIn(TOKEN, str(ctx.exception))


class Validation(Base):
    def run_offline(self, *extra, probe_data=None, collab=True):
        with mock.patch.object(ig_publish, "run_ffprobe", return_value=(probe_data or PROBE_9x16, "ffprobe")):
            return self.run_main(self.argv(*extra, collab=collab))

    def test_wrong_extension(self):
        mov = self.dir / "clip.mov"
        mov.write_bytes(mp4_bytes())
        self.video = mov
        self.assertEqual(self.run_offline(), 2)
        self.assertEqual(self.session.calls, [])
        self.assertIn(".mp4", self.result["error"])

    def test_missing_file(self):
        self.video = self.dir / "nope.mp4"
        self.assertEqual(self.run_offline(), 2)
        self.assertIn("not found", self.result["error"])

    def test_not_really_mp4(self):
        self.video.write_bytes(b"RIFF....AVI LIST" * 10)
        self.assertEqual(self.run_offline(), 2)
        self.assertIn("ftyp", self.result["error"])

    def test_too_large(self):
        with mock.patch.object(ig_publish, "MAX_FILE_BYTES", 100):
            self.assertEqual(self.run_offline(), 2)
        self.assertIn("300 MB", self.result["error"])

    def test_duration_limits(self):
        self.assertEqual(self.run_offline(probe_data=probe(format={"duration": "2.5"})), 2)
        self.assertIn("at least 3s", self.result["error"])
        self.assertEqual(self.run_offline(probe_data=probe(format={"duration": "901"})), 2)
        self.assertIn("15 minutes", self.result["error"])

    def test_aspect_limits_and_9x16_warning(self):
        self.assertEqual(self.run_offline(probe_data=probe(video={"width": 1100, "height": 100})), 2)
        self.assertIn("aspect ratio", self.result["error"])
        self.assertEqual(self.run_offline(probe_data=probe(video={"width": 1080, "height": 1080})), 0, self.stderr)
        self.assertTrue(any("not 9:16" in w for w in self.result["warnings"]))

    def test_rotation_is_respected(self):
        rotated = probe(video={"width": 1920, "height": 1080, "side_data_list": [{"rotation": -90}]})
        self.assertEqual(self.run_offline(probe_data=rotated), 0, self.stderr)
        self.assertFalse(any("not 9:16" in w for w in self.result["warnings"]))

    def test_spec_warnings(self):
        data = probe(video={"codec_name": "vp9", "avg_frame_rate": "120/1", "width": 2160, "height": 3840})
        data["streams"][1].update(codec_name="opus", sample_rate="96000")
        self.assertEqual(self.run_offline(probe_data=data), 0, self.stderr)
        text = " ".join(self.result["warnings"])
        for needle in ("vp9", "120.00 fps", "2160px", "opus", "96000"):
            self.assertIn(needle, text)

    def test_moov_after_mdat_warns(self):
        self.video.write_bytes(mp4_bytes(moov_first=False))
        self.assertEqual(self.run_offline(), 0, self.stderr)
        self.assertTrue(any("faststart" in w for w in self.result["warnings"]))

    def test_no_ffprobe_skips_with_warning(self):
        with mock.patch.object(ig_publish, "run_ffprobe", return_value=(None, "ffprobe not found")):
            self.assertEqual(self.run_main(self.argv()), 0, self.stderr)
        self.assertTrue(any("skipped the duration" in w for w in self.result["warnings"]))

    def test_caption_limits(self):
        self.assertEqual(self.run_offline("--caption", "x" * 2201), 2)
        self.assertEqual(self.run_offline("--caption", " ".join(f"#t{i}" for i in range(31))), 2)
        self.assertEqual(self.run_offline("--caption", " ".join(f"@u{i}" for i in range(21))), 2)
        self.assertEqual(self.session.calls, [])

    def test_caption_file_utf8(self):
        cap = self.dir / "caption.txt"
        cap.write_text("Dry mouth? Not today. \U0001F427\n", encoding="utf-8")
        self.assertEqual(self.run_offline("--caption-file", str(cap)), 0, self.stderr)
        create = next(c for c in self.session.calls if c.path.endswith(f"/{UID}/media"))
        self.assertEqual(create.data["caption"], "Dry mouth? Not today. \U0001F427")

    def test_collaborator_rules(self):
        argv = self.argv(collab=False) + ["--collaborator", "a1,b2", "--collaborator", "c3", "--collaborator", "d4"]
        with mock.patch.object(ig_publish, "run_ffprobe", return_value=(PROBE_9x16, "ffprobe")):
            self.assertEqual(self.run_main(argv), 2)
        self.assertIn("at most 3", self.result["error"])
        self.assertEqual(self.run_offline("--collaborator", "bad name!", collab=False), 2)
        self.assertEqual(self.run_offline("--collaborator", USERNAME, collab=False), 2)
        self.assertEqual(self.run_offline("--collaborator", "@NokkomoMints", collab=False), 0, self.stderr)
        self.assertEqual(self.result["collaborators"], ["NokkomoMints"])

    def test_thumb_offset_must_be_inside_video(self):
        self.assertEqual(self.run_offline("--thumb-offset", "9000"), 2)
        self.assertEqual(self.run_offline("--thumb-offset", "-1"), 2)
        self.assertEqual(self.session.calls, [])

    def test_bad_cli_value_still_writes_result(self):
        self.assertEqual(self.run_main(self.argv("--thumb-offset", "abc")), 2)
        self.assertEqual(self.file_result["exit_code"], 2)
        self.assertIn("thumb-offset", self.file_result["error"])


FB = "https://graph.facebook.com/v26.0"


class FacebookMode(Base):
    login = "facebook"

    def test_default_login_is_facebook(self):
        self.env_file.write_text(f"IG_ACCESS_TOKEN={TOKEN}\nIG_USER_ID={UID}\n", encoding="utf-8")
        cfg = ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.assertEqual((cfg.login, cfg.host), ("facebook", "https://graph.facebook.com"))

    def test_invalid_login_value(self):
        self.write_env(login="twitter")
        self.assertEqual(self.run_main(self.argv()), 2)
        self.assertIn("IG_LOGIN", self.result["error"])

    def test_env_var_overrides_login(self):
        with mock.patch.dict(os.environ, {"IG_LOGIN": "instagram"}):
            cfg = ig_publish.load_config(str(self.env_file), require_user_id=True)
        self.assertEqual(cfg.login, "instagram")

    def test_full_sequence_on_graph_facebook(self):
        code = self.run_main(self.argv("--caption", "gym day"))
        self.assertEqual(code, 0, self.stderr)
        calls = self.session.calls
        self.assertEqual([(c.method, c.host, c.path) for c in calls], [
            ("GET", "graph.facebook.com", f"/v26.0/{UID}"),
            ("GET", "graph.facebook.com", f"/v26.0/{UID}/content_publishing_limit"),
            ("POST", "graph.facebook.com", f"/v26.0/{UID}/media"),
            ("POST", "rupload.facebook.com", f"/ig-api-upload/v26.0/{CID}"),
            ("GET", "graph.facebook.com", f"/v26.0/{CID}"),
            ("GET", "graph.facebook.com", f"/v26.0/{CID}"),
            ("POST", "graph.facebook.com", f"/v26.0/{UID}/media_publish"),
            ("GET", "graph.facebook.com", f"/v26.0/{MID}"),
            ("GET", "graph.facebook.com", f"/v26.0/{MID}/collaborators"),
        ])
        ident, limit, create, upload, _, _, publish, media, collab = calls
        self.assertEqual(ident.params, {"fields": "id,username"})
        # share_to_feed is not a documented resumable parameter, so it is not sent by default
        self.assertEqual(create.data, {"media_type": "REELS", "upload_type": "resumable", "caption": "gym day",
                                       "collaborators": '["nokkomomints"]'})
        self.assertEqual(upload.headers["Authorization"], f"OAuth {TOKEN}")
        self.assertEqual(upload.headers["file_size"], str(self.video.stat().st_size))
        self.assertEqual(upload.data, self.video.read_bytes())
        self.assertEqual(publish.data, {"creation_id": CID})
        self.assertEqual(media.params, {"fields": "id,permalink,shortcode,timestamp,media_product_type"})
        for c in calls:
            self.assertNotIn("access_token", c.url)
            if c.host == "graph.facebook.com":
                self.assertEqual(c.headers["Authorization"], f"Bearer {TOKEN}")
        self.assertFalse(any(c.path.endswith("/me") for c in calls))
        r = self.result
        self.assertTrue(r["ok"] and r["published"])
        self.assertEqual((r["login"], r["api_host"]), ("facebook", "https://graph.facebook.com"))
        self.assertEqual(r["collaborators_status"], "invited")
        self.assertEqual(r["collaborator_invites"], {"nokkomomints": "Pending"})
        self.assertIsNone(r["share_to_feed"])
        self.assertFalse(any("Facebook Login only" in w for w in r["warnings"]))
        self.assert_no_token_leak()

    def test_username_checked_via_ig_user_node_before_any_write(self):
        code = self.run_main(self.argv(), Api(username="someoneelse"))
        self.assertEqual(code, 1)
        self.assertEqual([(c.method, c.host, c.path) for c in self.session.calls],
                         [("GET", "graph.facebook.com", f"/v26.0/{UID}")])
        self.assertIn("@someoneelse", self.result["error"])
        self.assertTrue(self.result["retry_safe"])

    def test_publish_needs_ig_user_id(self):
        self.write_env(user_id=False)
        self.assertEqual(self.run_main(self.argv()), 2)
        self.assertEqual(self.session.calls, [])
        self.assertIn("IG_USER_ID", self.result["error"])

    def test_share_to_feed_rules(self):
        self.assertEqual(self.run_main(self.argv("--share-to-feed")), 0, self.stderr)
        create = next(c for c in self.session.calls if c.path.endswith(f"/{UID}/media"))
        self.assertEqual(create.data["share_to_feed"], "true")
        self.assertTrue(any("share_to_feed" in w for w in self.result["warnings"]))
        self.assertEqual(self.run_main(self.argv("--no-share-to-feed")), 0, self.stderr)
        create = next(c for c in self.session.calls if c.path.endswith(f"/{UID}/media"))
        self.assertEqual(create.data["share_to_feed"], "false")
        self.assertEqual(self.run_main(self.argv("--video-url", "https://cdn.example.com/a.mp4")), 0, self.stderr)
        create = next(c for c in self.session.calls if c.path.endswith(f"/{UID}/media"))
        self.assertEqual(create.data["share_to_feed"], "true")  # documented for video_url containers

    def test_collaborator_not_attached_exits_3(self):
        api = Api(collaborators=FakeResponse(200, {"data": [{"id": "5", "username": "someone", "invite_status": "Pending"}]}))
        self.assertEqual(self.run_main(self.argv(), api), 3)
        self.assertEqual(self.result["collaborators_status"], "missing")
        self.assertTrue(self.result["published"])
        self.assertIn("@nokkomomints", self.result["error"])

    def test_collaborator_rejected_hint(self):
        err = FakeResponse(400, {"error": {"message": "Invalid collaborators: user cannot be tagged", "code": 100}})
        self.assertEqual(self.run_main(self.argv(), Api(create=err)), 1)
        self.assertIn("allows collaborator tags", self.result["error"])
        self.assertNotIn("--video-url", self.result["error"])

    def test_dry_run_plan_uses_graph_facebook_and_no_network(self):
        boom = AssertionError("network used in dry run")
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(ig_publish.requests, "Session", side_effect=boom), \
                mock.patch.object(socket, "socket", side_effect=boom), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ig_publish.main(self.argv("--dry-run"))
        self.assertEqual(code, 0, err.getvalue())
        plan = json.loads(out.getvalue())["planned_requests"]
        self.assertEqual(plan[0]["url"], f"{FB}/{UID}")
        self.assertEqual(plan[0]["params"], {"fields": "id,username"})
        self.assertTrue(all(urlsplit(s["url"]).hostname in ("graph.facebook.com", "rupload.facebook.com") for s in plan))
        self.assertNotIn("share_to_feed", plan[2]["form"])
        self.assertNotIn(TOKEN, out.getvalue() + err.getvalue())

    def test_verify_only_with_user_id(self):
        code = self.run_main(self.argv("--verify-only", video=False))
        self.assertEqual(code, 0, self.stderr)
        self.assertEqual([(c.method, c.path) for c in self.session.calls], [
            ("GET", "/v26.0/me/permissions"), ("GET", f"/v26.0/{UID}"), ("GET", f"/v26.0/{UID}/content_publishing_limit")])
        self.assertIn("instagram_content_publish", self.result["permissions"])
        self.assertEqual(self.result["username"], USERNAME)

    def test_verify_only_lists_pages_when_user_id_missing(self):
        self.write_env(f"FB_APP_ID={APP_ID}", f"FB_APP_SECRET={APP_SECRET}", user_id=False)
        code = self.run_main(self.argv("--verify-only", video=False))
        self.assertEqual(code, 1)  # IG_USER_ID still has to be added, but every other check ran
        paths = [c.path for c in self.session.calls]
        self.assertEqual(paths, ["/v26.0/me/permissions", "/v26.0/debug_token", "/v26.0/me/accounts",
                                 f"/v26.0/{UID}", f"/v26.0/{UID}/content_publishing_limit"])
        accounts = next(c for c in self.session.calls if c.path.endswith("/me/accounts"))
        self.assertEqual(accounts.params, {"fields": "name,instagram_business_account{id,username}"})
        self.assertNotIn("access_token", accounts.params["fields"])  # never asks for Page tokens
        self.assertIn(f"IG_USER_ID={UID}", self.result["error"])
        self.assertIn("Nokkomo Noki", self.stderr)
        self.assertEqual(self.result["pages"][1]["ig_user_id"], UID)
        self.assertEqual(self.result["token"]["type"], "USER")
        self.assertEqual(self.writes(), [])
        self.assert_no_token_leak()

    def test_verify_only_page_token_fallback(self):
        self.write_env(user_id=False)
        api = Api(permissions=FakeResponse(400, {"error": {"message": "(#100) not for Page tokens", "code": 100}}),
                  accounts=FakeResponse(400, {"error": {"message": "(#100) Tried accessing nonexisting field (accounts)", "code": 100}}),
                  me=FakeResponse(200, {"id": PAGE_ID, "name": "Nokkomo Noki",
                                        "instagram_business_account": {"id": UID, "username": USERNAME}}))
        self.assertEqual(self.run_main(self.argv("--verify-only", video=False), api), 1)
        self.assertIn(f"IG_USER_ID={UID}", self.result["error"])

    def test_verify_only_missing_permission_fails(self):
        api = Api(permissions=FakeResponse(200, {"data": [{"permission": "instagram_basic", "status": "granted"},
                                                          {"permission": "instagram_content_publish", "status": "declined"}]}))
        self.assertEqual(self.run_main(self.argv("--verify-only", video=False), api), 1)
        self.assertIn("instagram_content_publish", self.result["error"])
        self.assertIn("pages_read_engagement", self.result["error"])

    def test_token_expiry_warning(self):
        soon = (ig_publish._dt.datetime.now(ig_publish._dt.timezone.utc) + ig_publish._dt.timedelta(days=3)).isoformat()
        self.write_env(f"IG_TOKEN_EXPIRES_AT={soon}")
        self.assertEqual(self.run_main(self.argv("--dry-run")), 0, self.stderr)
        self.assertTrue(any("expires in" in w for w in self.result["warnings"]))


class TokenRefresh(Base):
    login = "facebook"

    def env_text(self):
        return self.env_file.read_text(encoding="utf-8")

    def test_facebook_exchange_rewrites_env_file(self):
        self.write_env("# my notes", f"FB_APP_ID={APP_ID}", f"FB_APP_SECRET={APP_SECRET}")
        before = self.env_text()
        code = self.run_main(self.argv("--refresh-token", video=False, collab=False))
        self.assertEqual(code, 0, self.stderr)
        exchange, check = self.session.calls
        self.assertEqual((exchange.method, exchange.host, exchange.path),
                         ("GET", "graph.facebook.com", "/v26.0/oauth/access_token"))
        self.assertEqual(exchange.params, {"grant_type": "fb_exchange_token", "client_id": APP_ID,
                                           "client_secret": APP_SECRET, "fb_exchange_token": TOKEN})
        self.assertNotIn("Authorization", exchange.headers)
        self.assertEqual((check.path, check.headers["Authorization"]), (f"/v26.0/{UID}", f"Bearer {NEW_TOKEN}"))
        text = self.env_text()
        self.assertIn(f"IG_ACCESS_TOKEN={NEW_TOKEN}\n", text)
        self.assertNotIn(TOKEN, text)
        self.assertIn("# my notes", text)
        self.assertIn(f"FB_APP_SECRET={APP_SECRET}", text)
        self.assertRegex(text, r"IG_TOKEN_EXPIRES_AT=20\d\d-")
        self.assertEqual((self.env_file.parent / "instagram.env.bak").read_text(encoding="utf-8"), before)
        self.assertTrue(self.result["token_refreshed"])
        self.assertFalse(self.result["published"])
        self.assert_no_token_leak()

    def test_facebook_refresh_without_app_credentials(self):
        self.assertEqual(self.run_main(self.argv("--refresh-token", video=False, collab=False)), 2)
        self.assertEqual(self.session.calls, [])
        self.assertIn("FB_APP_ID", self.result["error"])
        self.assertIn(TOKEN, self.env_text())  # untouched

    def test_instagram_refresh(self):
        self.write_env(login="instagram")
        code = self.run_main(self.argv("--refresh-token", video=False, collab=False))
        self.assertEqual(code, 0, self.stderr)
        refresh, check = self.session.calls
        self.assertEqual((refresh.host, refresh.path), ("graph.instagram.com", "/refresh_access_token"))
        self.assertEqual(refresh.params, {"grant_type": "ig_refresh_token", "access_token": TOKEN})
        self.assertEqual((check.path, check.headers["Authorization"]), ("/v26.0/me", f"Bearer {NEW_TOKEN}"))
        self.assertIn(f"IG_ACCESS_TOKEN={NEW_TOKEN}", self.env_text())
        self.assert_no_token_leak()

    def test_refresh_error_keeps_old_token(self):
        self.write_env(login="instagram")
        err = FakeResponse(400, {"error": {"message": f"token {TOKEN} must be at least 24 hours old", "code": 190}})
        self.assertEqual(self.run_main(self.argv("--refresh-token", video=False, collab=False), Api(refresh=err)), 1)
        self.assertIn(TOKEN, self.env_text())
        self.assertFalse((self.env_file.parent / "instagram.env.bak").exists())
        self.assert_no_token_leak()

    def test_new_token_for_wrong_account_is_reported(self):
        self.write_env(f"FB_APP_ID={APP_ID}", f"FB_APP_SECRET={APP_SECRET}")
        code = self.run_main(self.argv("--refresh-token", video=False, collab=False), Api(username="other"))
        self.assertEqual(code, 1)
        self.assertIn("checking it failed", self.result["error"])
        self.assertIn(".bak", self.result["error"])


class EnvFileUpdate(unittest.TestCase):
    def test_update_keeps_other_lines_and_appends(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.env"
            p.write_text("# c\nexport IG_ACCESS_TOKEN=old\nIG_USER_ID=1\n", encoding="utf-8")
            backup = ig_publish.update_env_file(p, {"IG_ACCESS_TOKEN": "new", "IG_TOKEN_EXPIRES_AT": "2027-01-01T00:00:00+00:00"})
            self.assertEqual(p.read_text(encoding="utf-8"),
                             "# c\nIG_ACCESS_TOKEN=new\nIG_USER_ID=1\nIG_TOKEN_EXPIRES_AT=2027-01-01T00:00:00+00:00\n")
            self.assertEqual(backup.read_text(encoding="utf-8"), "# c\nexport IG_ACCESS_TOKEN=old\nIG_USER_ID=1\n")
            self.assertEqual(ig_publish.parse_env_file(p)["IG_ACCESS_TOKEN"], "new")


class Ffprobe(unittest.TestCase):
    def test_winget_glob_used_when_not_on_path(self):
        fake = r"C:\Users\PC\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_x\ffmpeg-9.0-full_build\bin\ffprobe.exe"
        with mock.patch.dict(os.environ, {"LOCALAPPDATA": r"C:\Users\PC\AppData\Local"}), \
                mock.patch.object(ig_publish.os, "name", "nt"), \
                mock.patch.object(ig_publish.shutil, "which", return_value=None), \
                mock.patch.object(ig_publish.glob, "glob", side_effect=lambda pat: [fake] if pat.endswith("ffprobe.exe") else []):
            os.environ.pop("FFPROBE", None)
            self.assertEqual(ig_publish.find_ffprobe_candidates(), [fake])

    def test_ffprobe_falls_back_to_next_candidate(self):
        ok = mock.Mock(returncode=0, stdout=json.dumps(PROBE_9x16).encode())
        crash = mock.Mock(returncode=-1073741819, stdout=b"")
        with mock.patch.object(ig_publish, "find_ffprobe_candidates", return_value=["pinokio_ffprobe", "winget_ffprobe"]), \
                mock.patch.object(ig_publish.subprocess, "run", side_effect=[crash, ok]):
            data, exe = ig_publish.run_ffprobe(Path("x.mp4"))
        self.assertEqual(exe, "winget_ffprobe")
        self.assertEqual(data["format"]["duration"], "9.000000")


if __name__ == "__main__":
    unittest.main()
