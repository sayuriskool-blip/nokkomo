#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# ---------------------------------------------------------------------------------------------
# Official Meta docs this script follows (read 2026-10-24; latest Graph version shown there: v26.0)
#
#   Content publishing guide (hosts per login type, container -> publish flow, status codes,
#   100 posts / 24 h, "poll once per minute for no more than 5 minutes"):
#     https://developers.facebook.com/docs/instagram-platform/content-publishing/
#     (markdown: https://developers.facebook.com/documentation/instagram-platform/content-publishing.md)
#   Resumable uploads (upload_type=resumable, rupload.facebook.com/ig-api-upload/<ver>/<id>,
#   headers "Authorization: OAuth <token>", "offset", "file_size"; Reels params incl. collaborators):
#     https://developers.facebook.com/documentation/instagram-platform/content-publishing/resumable-uploads
#   IG User Media (POST /<IG_ID>/media params: media_type=REELS, caption, share_to_feed, collaborators,
#   cover_url, thumb_offset, is_ai_generated; Reel specs: MP4/MOV, 3 s - 15 min, <= 300 MB,
#   aspect 0.01:1 - 10:1 (9:16 recommended), <= 1920 columns, 23-60 fps, moov atom at the front):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media
#   IG Container (GET /<container>?fields=status_code,status; EXPIRED/ERROR/FINISHED/IN_PROGRESS/PUBLISHED):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-container
#   IG User Media Publish (POST /<IG_ID>/media_publish creation_id=...; config_issue partial success):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media_publish
#   IG User Content Publishing Limit (GET /<IG_ID>/content_publishing_limit?fields=config,quota_usage):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit
#   IG Media (permalink, shortcode; collaborators edge is "Facebook Login only"):
#     https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-media/collaborators
#   Error codes (2207xxx subcodes used for hints below):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/error-codes
#   Platform overview ("Collaborators: Facebook Login for Business only", permissions, rate limiting):
#     https://developers.facebook.com/documentation/instagram-platform/overview
#   Instagram Login: get started (GET /me fields user_id, username, account_type = Business|Media_Creator)
#   and Business Login (scopes instagram_business_basic + instagram_business_content_publish,
#   short-lived 1 h tokens -> long-lived 60 day tokens, refresh via /refresh_access_token):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/get-started
#     https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/business-login
#   Changelog (trial reels + AI label available on Instagram Login; no entry adds collaborators or
#   resumable upload to Instagram Login):
#     https://developers.facebook.com/docs/instagram-platform/changelog
#   Meta's official Reels sample (same upload headers, uses the container's returned "uri"):
#     https://github.com/fbsamples/reels_publishing_apis/tree/main/insta_reels_publishing_api_sample
#
#   Facebook Login variant (IG_LOGIN=facebook, host graph.facebook.com):
#   Instagram API with Facebook Login (content publishing works for Business AND Creator accounts):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login
#   Get started (Page connected to the IG account, GET /me/accounts, GET /<page>?fields=instagram_business_account):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/get-started
#   IG User (GET /<IG_USER_ID>?fields=username; Facebook User access token, instagram_basic +
#   pages_read_engagement):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user
#   Facebook Login for Business onboarding (scope instagram_basic,instagram_content_publish,
#   pages_show_list,pages_read_engagement; GET /me/accounts?fields=...,instagram_business_account):
#     https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/business-login-for-instagram
#   Long-lived tokens (GET /oauth/access_token?grant_type=fb_exchange_token&client_id&client_secret;
#   ~60 days; Page tokens from a long-lived User token have no expiry):
#     https://developers.facebook.com/documentation/facebook-login/guides/access-tokens/get-long-lived
#     https://developers.facebook.com/documentation/facebook-login/guides/access-tokens
#   App creation (Business type app, Instagram product > "API setup with Facebook login") and
#   App Review (own/managed business: Standard Access, no App Review; an app uses Facebook Login or
#   Instagram Login, not both):
#     https://developers.facebook.com/documentation/instagram-platform/create-an-instagram-app
#     https://developers.facebook.com/documentation/instagram-platform/app-review
# ---------------------------------------------------------------------------------------------
"""Publish a local MP4 as an Instagram Reel through Meta's official Instagram API.

    python ig_publish.py VIDEO.mp4 --expect-username NAME [--caption TEXT | --caption-file PATH]
           [--collaborator USERNAME ...] [--share-to-feed | --no-share-to-feed] [--thumb-offset MS]
           [--cover-url URL] [--video-url URL] [--ai-generated] [--result-json PATH] [--env-file PATH]
           [--poll-timeout SEC] [--poll-interval SEC] [--max-retries N]
           [--dry-run | --verify-only | --refresh-token]

Two API variants, picked by IG_LOGIN (env var or env file; default "facebook"):
  facebook   Instagram API with Facebook Login. Host graph.facebook.com. The Instagram professional
             account (Business or Creator) must be connected to a Facebook Page. Token: a Facebook
             User access token (or that Page's access token) with instagram_basic,
             instagram_content_publish, pages_read_engagement (+ pages_show_list to list Pages;
             + ads_read or ads_management if the Page role comes through a Business portfolio).
             Local upload (upload_type=resumable) and collaborators are documented for this variant.
  instagram  Instagram API with Instagram Login. Host graph.instagram.com. Instagram User access
             token with instagram_business_basic + instagram_business_content_publish. Meta documents
             resumable upload and collaborators as Facebook-Login-only (see caveats).

Flow (token always in the Authorization header on publishing calls, never in a URL):
  1. facebook: GET /<IG_USER_ID>?fields=id,username       instagram: GET /me?fields=user_id,username,account_type
     -> abort unless username == --expect-username (case-insensitive)
  2. GET  /<IG_USER_ID>/content_publishing_limit         abort if the 24 h quota is used up
  3. POST /<IG_USER_ID>/media  media_type=REELS upload_type=resumable [caption] [collaborators]
                               [share_to_feed] [thumb_offset] [cover_url] [is_ai_generated]
  4. POST https://rupload.facebook.com/ig-api-upload/<ver>/<container>   headers Authorization: OAuth,
     offset: 0, file_size: <bytes>; body = the local file
  5. GET  /<container>?fields=status_code,status         until FINISHED (ERROR / EXPIRED -> fail)
  6. POST /<IG_USER_ID>/media_publish creation_id=<container>   (never blindly retried)
  7. GET  /<media>?fields=id,permalink,shortcode,timestamp[,media_product_type on facebook]
  8. GET  /<media>/collaborators                         (only when collaborators were requested)

Modes
  --verify-only    config + token + username + publishing limit (+ the file, if given). GET calls only.
                   facebook: also checks the token's permissions (GET /me/permissions), lists the
                   token's Pages with their linked Instagram account ids when IG_USER_ID is missing
                   (GET /me/accounts?fields=name,instagram_business_account{id,username}), and shows
                   the token's type and expiry via GET /debug_token when FB_APP_ID/FB_APP_SECRET are set.
  --dry-run        validates the file and config and prints every request that WOULD be made (token
                   masked). Makes no network calls at all; works even without `requests` installed.
  --refresh-token  gets a fresh long-lived token and rewrites IG_ACCESS_TOKEN (and IG_TOKEN_EXPIRES_AT)
                   in the env file (old file kept as <file>.bak). Publishes nothing.
                   instagram: GET graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token
                     (the token must be >= 24 h old and still valid; each refresh gives 60 days).
                   facebook: GET graph.facebook.com/<ver>/oauth/access_token?grant_type=fb_exchange_token
                     with FB_APP_ID + FB_APP_SECRET from the env file (App Dashboard > App settings >
                     Basic). Long-lived User tokens last about 60 days and cannot be renewed once
                     expired. Without the app id/secret, renew by hand: Graph API Explorer > pick the
                     app > Generate Access Token (same permissions) > Access Token Debugger > "Extend
                     Access Token", then paste the new token into the env file yourself. A Page token
                     fetched with a long-lived User token (GET /me/accounts) has no expiry date.

Credentials: %USERPROFILE%\\.nokkomo\\instagram.env (or --env-file) with KEY=VALUE lines
  IG_LOGIN=facebook         or instagram (default facebook)
  IG_ACCESS_TOKEN=...       the long-lived access token for the chosen variant
  IG_USER_ID=...            facebook: the Instagram Business account id linked to the Page (the
                            `instagram_business_account` id; --verify-only lists it). instagram: the
                            `user_id` from GET /me (--verify-only prints it). Required to publish.
  IG_API_VERSION=v26.0      optional
  FB_APP_ID / FB_APP_SECRET optional, facebook only: enables --refresh-token and the expiry check
  IG_TOKEN_EXPIRES_AT=...   written by --refresh-token; used to warn before the token runs out
Environment variables with the same names override the file. Tokens and secrets are never printed.
FFPROBE=path optionally points at ffprobe; otherwise PATH, then (Windows) the winget Gyan.FFmpeg
install is tried. Without ffprobe the duration/aspect checks are skipped with a warning.

Known doc caveats (read this before the first live post)
  * instagram variant, resumable (local file) upload: Meta's docs say upload_type=resumable is "only
    for apps that have implemented Facebook Login for Business". It is attempted anyway; if Meta
    rejects it the run fails before anything is published and says to use --video-url (a public
    HTTPS URL Meta fetches, the documented Instagram Login path; the local file is still validated).
  * instagram variant, collaborators: the platform overview marks Collaborators as "Facebook Login
    for Business only". The script sends it anyway; a rejection fails before publishing; a silent
    drop is caught (or cannot be confirmed) by step 8 and the run exits 3.
  * share_to_feed: documented for standard (video_url) Reels containers but missing from the
    resumable upload's parameter list ("Other parameters are not supported"). facebook variant: it is
    only sent with --video-url, or when --share-to-feed / --no-share-to-feed is given explicitly (with a
    warning); otherwise Instagram's default applies. instagram variant: always sent (as before).
  * Collaborators always have to accept the invite in the Instagram app; until then the read-back
    shows invite_status "Pending" (counted as attached). Only accounts that allow collaborator tags
    are returned by the read-back.

Output: progress goes to stderr; a JSON result goes to stdout (ASCII-escaped) and to --result-json.
Exit codes (also in the JSON as "exit_code"):
  0  success (published, or the dry run / verification passed)
  1  failed, nothing was published ("retry_safe": true unless noted)
  2  bad usage, config or video file; nothing was published, no write call was made
  3  PUBLISHED but needs a manual check (collaborator not confirmed, permalink unread, caption
     dropped, result file not written). "published": true. Do NOT retry: it would post twice.
  4  publish outcome UNKNOWN (the publish call failed in a way that may have posted). Do NOT retry
     until you have looked at the account.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import time
import traceback
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlencode, urlsplit

try:  # dry runs and validation work without it; network calls need it
    import requests
except ImportError:  # pragma: no cover - exercised only on machines without the venv
    requests = None  # type: ignore[assignment]

__version__ = "1.1.0"

# ---- API endpoints -------------------------------------------------------------------------
LOGIN_FACEBOOK, LOGIN_INSTAGRAM = "facebook", "instagram"
DEFAULT_LOGIN = LOGIN_FACEBOOK
HOSTS = {LOGIN_FACEBOOK: "https://graph.facebook.com", LOGIN_INSTAGRAM: "https://graph.instagram.com"}
GRAPH_HOST = HOSTS[LOGIN_INSTAGRAM]  # kept for backwards compatibility
RUPLOAD_BASE = "https://rupload.facebook.com/ig-api-upload"
ALLOWED_UPLOAD_HOSTS = {"rupload.facebook.com", "rupload.instagram.com"}
DEFAULT_API_VERSION = "v26.0"
ME_FIELDS = "user_id,username,account_type"          # instagram: GET /me
IG_USER_FIELDS = "id,username"                       # facebook: GET /<IG_USER_ID>
PAGES_FIELDS = "name,instagram_business_account{id,username}"
CONTAINER_FIELDS = "status_code,status"
MEDIA_FIELDS = {LOGIN_INSTAGRAM: "id,permalink,shortcode,timestamp",
                LOGIN_FACEBOOK: "id,permalink,shortcode,timestamp,media_product_type"}
LIMIT_FIELDS = "config,quota_usage"
IG_REFRESH_URL = "https://graph.instagram.com/refresh_access_token"
FB_REQUIRED_PERMISSIONS = ("instagram_basic", "instagram_content_publish", "pages_read_engagement")
FB_HELPFUL_PERMISSIONS = ("pages_show_list",)
TOKEN_WARN_DAYS = 10
USER_AGENT = f"nokkomo-ig-publish/{__version__}"

# ---- Reel limits (IG User Media reference, "Reel Specifications") ---------------------------
MAX_FILE_BYTES = 300 * 1000 * 1000  # "File size: 300MB maximum" (decimal MB, the conservative reading)
MIN_DURATION_S = 3.0
MAX_DURATION_S = 15 * 60.0
MIN_ASPECT, MAX_ASPECT = 0.01, 10.0  # width / height
TARGET_ASPECT = 9 / 16
ASPECT_TOLERANCE = 0.01  # relative
MAX_WIDTH = 1920
MIN_FPS, MAX_FPS = 23.0, 60.0
MAX_VIDEO_BITRATE = 25_000_000
MAX_AUDIO_SAMPLE_RATE = 48_000
GOOD_VIDEO_CODECS = {"h264", "hevc"}
CAPTION_MAX_CHARS, CAPTION_MAX_HASHTAGS, CAPTION_MAX_MENTIONS = 2200, 30, 20
MAX_COLLABORATORS = 3
USERNAME_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")

# ---- Retry policy --------------------------------------------------------------------------
TRANSIENT_HTTP = {429, 500, 502, 503, 504}
RATE_LIMIT_CODES = {4, 17, 32, 613}
TRANSIENT_CODES = {1, 2, 341} | RATE_LIMIT_CODES
TRANSIENT_SUBCODES = {2207001, 2207003, 2207032}
GRAPH_TIMEOUT = (10, 60)  # (connect, read) seconds
UPLOAD_TIMEOUT = (10, 600)

CONTAINER_ERROR_HINTS = {
    "2207001": "Instagram server error. Run again (a new container is created).",
    "2207003": "Timed out fetching the media. Run again.",
    "2207020": "The container expired. Run again to create a new one.",
    "2207026": "Unsupported video format. Re-encode as MP4 H.264/AAC, 23-60 fps, <= 1920 px wide, "
               "moov atom at the front (ffmpeg ... -c:v libx264 -c:a aac -movflags +faststart).",
    "2207052": "Meta could not fetch the media from the URL. It must be public HTTPS.",
    "2207053": "Unknown upload error. Run again (a new container is created).",
    "2207057": "thumb_offset is outside the video's duration.",
}

EXIT_OK, EXIT_FAILED, EXIT_INVALID, EXIT_PUBLISHED_WITH_ISSUES, EXIT_UNKNOWN = 0, 1, 2, 3, 4


# ---- errors --------------------------------------------------------------------------------
class IgPublishError(Exception):
    exit_code = EXIT_FAILED


class UsageError(IgPublishError):
    exit_code = EXIT_INVALID


class ConfigError(IgPublishError):
    exit_code = EXIT_INVALID


class ValidationError(IgPublishError):
    exit_code = EXIT_INVALID


class SafetyError(IgPublishError):
    """A pre-flight safety check failed (wrong account, quota used up). Nothing was written."""


class ContainerError(IgPublishError):
    """The media container failed, expired or never finished processing. Nothing was published."""


class PublishUnknownError(IgPublishError):
    exit_code = EXIT_UNKNOWN


class ApiError(IgPublishError):
    def __init__(self, message: str, *, http_status: Optional[int] = None, code: Optional[int] = None,
                 subcode: Optional[int] = None, transient: bool = False, network: bool = False,
                 connect_failed: bool = False, retry_after: Optional[float] = None,
                 fbtrace_id: Optional[str] = None):
        super().__init__(message)
        self.http_status = http_status
        self.code = code
        self.subcode = subcode
        self.transient = transient
        self.network = network
        self.connect_failed = connect_failed
        self.retry_after = retry_after
        self.fbtrace_id = fbtrace_id


# ---- secrets -------------------------------------------------------------------------------
def mask_token(token: Optional[str]) -> str:
    """'IGAAxxxx...wxyz' style mask. Never returns more than 8 characters of the secret."""
    if not token:
        return "<missing>"
    if len(token) < 16:
        return "****"
    return f"{token[:4]}...{token[-4:]}"


class Redactor:
    """Replaces every registered secret in a string with its mask."""

    def __init__(self) -> None:
        self._secrets: List[str] = []

    def reset(self) -> None:
        self._secrets = []

    def add(self, secret: Optional[str]) -> None:
        if secret and len(secret) >= 8 and secret not in self._secrets:
            self._secrets.append(secret)

    def __call__(self, text: Any) -> str:
        text = str(text)
        for secret in self._secrets:
            if secret in text:
                text = text.replace(secret, mask_token(secret))
        return text


REDACT = Redactor()


def log(msg: str) -> None:
    print("[ig_publish] " + REDACT(msg), file=sys.stderr, flush=True)


# Indirection so tests can run with a fake clock.
def _sleep(seconds: float) -> None:
    time.sleep(seconds)


def _monotonic() -> float:
    return time.monotonic()


def _now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


# ---- config --------------------------------------------------------------------------------
@dataclass
class Config:
    token: str
    user_id: Optional[str]
    api_version: str
    env_file: Path
    env_file_found: bool
    sources: Dict[str, str] = field(default_factory=dict)
    login: str = DEFAULT_LOGIN
    fb_app_id: Optional[str] = None
    fb_app_secret: Optional[str] = None
    token_expires_at: Optional[str] = None

    @property
    def host(self) -> str:
        return HOSTS[self.login]


def default_env_file() -> Path:
    base = os.environ.get("USERPROFILE") or str(Path.home())
    return Path(base) / ".nokkomo" / "instagram.env"


def parse_env_file(path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    for lineno, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            # Never echo the line: it may hold the token.
            raise ConfigError(f"{path}, line {lineno}: expected KEY=VALUE")
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
        values[key] = value
    return values


def load_config(env_file: Optional[str], *, require_user_id: bool) -> Config:
    explicit = env_file is not None
    path = Path(os.path.expandvars(env_file)) if explicit else default_env_file()
    found = path.is_file()
    if explicit and not found:
        raise ConfigError(f"env file not found: {path}")
    file_values = parse_env_file(path) if found else {}

    sources: Dict[str, str] = {}

    def pick(key: str) -> Optional[str]:
        env_val = (os.environ.get(key) or "").strip()
        if env_val:
            sources[key] = f"environment variable {key}"
            return env_val
        file_val = (file_values.get(key) or "").strip()
        if file_val:
            sources[key] = f"env file {path}"
            return file_val
        return None

    # Register every secret before anything can be logged.
    app_secret = pick("FB_APP_SECRET")
    REDACT.add(app_secret)
    token = pick("IG_ACCESS_TOKEN")
    if not token:
        raise ConfigError(f"IG_ACCESS_TOKEN is not set (looked in the environment and {path})")
    REDACT.add(token)
    if len(token) < 20 or re.search(r"\s", token):
        raise ConfigError("IG_ACCESS_TOKEN looks malformed (shorter than 20 characters or contains whitespace)")

    login = (pick("IG_LOGIN") or DEFAULT_LOGIN).lower()
    if login not in HOSTS:
        raise ConfigError(f"IG_LOGIN must be 'facebook' or 'instagram', got {login!r}")

    user_id = pick("IG_USER_ID")
    if user_id and not user_id.isdigit():
        raise ConfigError("IG_USER_ID must be the numeric Instagram account id "
                          + ("(the Page's instagram_business_account id)" if login == LOGIN_FACEBOOK
                             else "(user_id from GET /me)"))
    if require_user_id and not user_id:
        raise ConfigError(f"IG_USER_ID is not set (looked in the environment and {path}); "
                          "run with --verify-only to find it")

    version = pick("IG_API_VERSION") or DEFAULT_API_VERSION
    if not re.fullmatch(r"v\d+\.\d+", version):
        raise ConfigError(f"IG_API_VERSION must look like v26.0, got {version!r}")
    app_id = pick("FB_APP_ID")
    if app_id and not app_id.isdigit():
        raise ConfigError("FB_APP_ID must be the numeric App ID from App settings > Basic")
    REDACT.add(f"{app_id}|{app_secret}" if app_id and app_secret else None)
    return Config(token=token, user_id=user_id, api_version=version, env_file=path, env_file_found=found,
                  sources=sources, login=login, fb_app_id=app_id, fb_app_secret=app_secret,
                  token_expires_at=pick("IG_TOKEN_EXPIRES_AT"))


def update_env_file(path: Path, updates: Dict[str, str]) -> Optional[Path]:
    """Rewrite KEY=VALUE lines in place (keeping comments/other keys), append missing keys.
    The previous file is kept as <name>.bak. Returns the backup path (None for a new file)."""
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else []
    remaining = dict(updates)
    out = []
    for raw in lines:
        stripped = raw.strip()
        body = stripped[7:].lstrip() if stripped.lower().startswith("export ") else stripped
        key = body.partition("=")[0].strip() if "=" in body and not body.startswith("#") else None
        if key in remaining:
            out.append(f"{key}={remaining.pop(key)}")
        else:
            out.append(raw)
    out.extend(f"{k}={v}" for k, v in remaining.items())
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if path.is_file():
        backup = path.with_name(path.name + ".bak")
        shutil.copyfile(path, backup)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text("\n".join(out) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return backup


# ---- request building (shared by real runs and --dry-run) -----------------------------------
def graph_url(version: str, path: str, host: str = GRAPH_HOST) -> str:
    return f"{host}/{version}/{path.lstrip('/')}"


def rupload_url(version: str, container_id: str) -> str:
    return f"{RUPLOAD_BASE}/{version}/{container_id}"


def graph_headers(token: str) -> Dict[str, str]:
    return {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT}


def rupload_headers(token: str, file_size: int) -> Dict[str, str]:
    return {"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(file_size),
            "User-Agent": USER_AGENT}


@dataclass
class PublishOptions:
    caption: Optional[str]
    collaborators: List[str]
    share_to_feed: Optional[bool]  # None = not given on the command line
    thumb_offset: Optional[int]
    cover_url: Optional[str]
    video_url: Optional[str]
    ai_generated: bool
    expect_username: Optional[str]


def share_to_feed_param(opts: PublishOptions, login: str) -> Optional[str]:
    """share_to_feed is documented for video_url Reels, not for resumable uploads (see caveats)."""
    if login == LOGIN_INSTAGRAM or opts.video_url:
        return "false" if opts.share_to_feed is False else "true"
    if opts.share_to_feed is None:
        return None  # facebook + resumable: not a documented parameter, so Instagram's default applies
    return "true" if opts.share_to_feed else "false"


def build_container_params(opts: PublishOptions, login: str = LOGIN_INSTAGRAM) -> Dict[str, str]:
    """Form fields for POST /<IG_USER_ID>/media. Arrays are JSON-encoded, booleans are true/false."""
    params: Dict[str, str] = {"media_type": "REELS"}
    if opts.video_url:
        params["video_url"] = opts.video_url
    else:
        params["upload_type"] = "resumable"
    feed = share_to_feed_param(opts, login)
    if feed is not None:
        params["share_to_feed"] = feed
    if opts.caption:
        params["caption"] = opts.caption
    if opts.collaborators:
        params["collaborators"] = json.dumps(opts.collaborators)
    if opts.cover_url:
        params["cover_url"] = opts.cover_url
    if opts.thumb_offset is not None:
        params["thumb_offset"] = str(opts.thumb_offset)
    if opts.ai_generated:
        params["is_ai_generated"] = "true"
    return params


# ---- HTTP client ---------------------------------------------------------------------------
def _backoff_delay(attempt: int, *, rate_limited: bool = False, retry_after: Optional[float] = None) -> float:
    if retry_after:
        return min(max(retry_after, 1.0), 300.0)
    base, cap = (30.0, 120.0) if rate_limited else (2.0, 60.0)
    return min(cap, base * (2 ** attempt)) * (0.75 + random.random() * 0.5)


def _as_int(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _api_error_from_response(resp: Any, payload: Any, what: str) -> ApiError:
    status = getattr(resp, "status_code", None)
    message = code = subcode = fbtrace = user_msg = None
    transient = status in TRANSIENT_HTTP
    if isinstance(payload, dict):
        err = payload.get("error")
        if isinstance(err, dict):
            message = err.get("message")
            code = _as_int(err.get("code"))
            subcode = _as_int(err.get("error_subcode"))
            fbtrace = err.get("fbtrace_id")
            user_msg = err.get("error_user_msg") or err.get("error_user_title")
            transient = transient or bool(err.get("is_transient"))
        elif payload.get("error_message"):  # OAuth-style {"error_type", "code", "error_message"}
            message = payload.get("error_message")
            code = _as_int(payload.get("code"))
        debug = payload.get("debug_info")  # rupload failures
        if isinstance(debug, dict):
            message = debug.get("message") or debug.get("type")
            try:  # the message is often JSON itself: {"success":false,"error":{"message":"..."}}
                inner = json.loads(message) if isinstance(message, str) else None
                if isinstance(inner, dict) and isinstance(inner.get("error"), dict):
                    message = f"{debug.get('type') or 'upload error'}: {inner['error'].get('message')}"
            except ValueError:
                pass
            transient = transient or bool(debug.get("retriable"))
        if not message and payload.get("success") is False:
            message = payload.get("message") or "success=false"
    if code in TRANSIENT_CODES or subcode in TRANSIENT_SUBCODES:
        transient = True
    if not message:
        body = (getattr(resp, "text", "") or "").strip()
        message = body[:300] if body else "empty response body"
    parts = [f"{what} failed: HTTP {status}"]
    if code is not None:
        parts.append(f"code {code}" + (f"/{subcode}" if subcode else ""))
    text = ", ".join(parts) + f": {message}"
    if user_msg and user_msg not in text:
        text += f" ({user_msg})"
    if code == 190:
        text += " -- the access token is invalid or expired; generate a new long-lived token (they last 60 days)"
    if fbtrace:
        text += f" [fbtrace_id {fbtrace}]"
    retry_after = None
    headers = getattr(resp, "headers", None) or {}
    try:
        retry_after = float(headers.get("Retry-After")) if headers.get("Retry-After") else None
    except (TypeError, ValueError):
        retry_after = None
    return ApiError(text, http_status=status, code=code, subcode=subcode, transient=transient,
                    retry_after=retry_after, fbtrace_id=fbtrace)


class GraphClient:
    """Tiny wrapper over requests.Session: auth headers, JSON parsing, error mapping, retries."""

    def __init__(self, token: str, api_version: str, *, max_retries: int = 4, host: str = GRAPH_HOST):
        self.token = token
        self.version = api_version
        self.host = host
        self.max_retries = max(0, max_retries)
        self._session = None

    @property
    def session(self):
        if self._session is None:
            if requests is None:
                raise ConfigError("the 'requests' package is required for network calls: "
                                  "pip install -r requirements.txt (bootstrap.sh does this)")
            self._session = requests.Session()
        return self._session

    def close(self) -> None:
        if self._session is not None:
            try:
                self._session.close()
            except Exception:
                pass

    def get(self, path: str, params: Optional[Dict[str, str]] = None, *, what: str) -> Dict[str, Any]:
        return self._call("GET", graph_url(self.version, path, self.host), params=params,
                          headers=graph_headers(self.token), what=what)

    def post(self, path: str, data: Dict[str, str], *, what: str, retry: bool = True) -> Dict[str, Any]:
        return self._call("POST", graph_url(self.version, path, self.host), data=data,
                          headers=graph_headers(self.token), what=what, retry=retry)

    def get_url(self, url: str, params: Dict[str, str], *, what: str) -> Dict[str, Any]:
        """GET a full URL whose credentials travel in the query string, as the token endpoints require."""
        return self._call("GET", url, params=params, headers={"User-Agent": USER_AGENT}, what=what)

    def upload(self, url: str, file_path: Path, file_size: int, *, what: str) -> Dict[str, Any]:
        return self._call("POST", url, headers=rupload_headers(self.token, file_size), file_path=file_path,
                          timeout=UPLOAD_TIMEOUT, what=what)

    def _call(self, method: str, url: str, *, params=None, data=None, headers=None, file_path=None,
              timeout=GRAPH_TIMEOUT, what: str, retry: bool = True) -> Dict[str, Any]:
        req_exc = requests.exceptions.RequestException if requests is not None else ()
        connect_timeout = requests.exceptions.ConnectTimeout if requests is not None else ()
        attempt = 0
        while True:
            try:
                if file_path is not None:
                    with open(file_path, "rb") as fh:
                        resp = self.session.request(method, url, params=params, data=fh, headers=headers,
                                                    timeout=timeout)
                else:
                    resp = self.session.request(method, url, params=params, data=data, headers=headers,
                                                timeout=timeout)
            except req_exc as exc:  # type: ignore[misc]
                err = ApiError(f"{what} failed: network error: {type(exc).__name__}: {exc}", transient=True,
                               network=True, connect_failed=isinstance(exc, connect_timeout))
            else:
                try:
                    payload = resp.json()
                except ValueError:
                    payload = None
                bad_payload = isinstance(payload, dict) and payload.get("success") is not True and (
                    "error" in payload or "debug_info" in payload)
                if resp.status_code < 400 and not bad_payload:
                    if not isinstance(payload, dict):
                        raise ApiError(f"{what} failed: HTTP {resp.status_code} with a non-JSON body",
                                       http_status=resp.status_code)
                    return payload
                err = _api_error_from_response(resp, payload, what)
            if not retry or not err.transient or attempt >= self.max_retries:
                raise err
            delay = _backoff_delay(attempt, rate_limited=err.code in RATE_LIMIT_CODES or err.http_status == 429,
                                   retry_after=err.retry_after)
            attempt += 1
            log(f"{err} -- retrying in {delay:.0f}s (attempt {attempt + 1} of {self.max_retries + 1})")
            _sleep(delay)


# ---- video validation ------------------------------------------------------------------------
@dataclass
class VideoInfo:
    path: str
    size_bytes: int
    mp4_boxes: List[str]
    duration_s: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    display_aspect: Optional[float] = None
    rotation: int = 0
    fps: Optional[float] = None
    video_codec: Optional[str] = None
    video_bitrate: Optional[int] = None
    audio_codec: Optional[str] = None
    audio_sample_rate: Optional[int] = None
    probed_with: Optional[str] = None


def scan_mp4_boxes(path: Path, max_boxes: int = 64) -> List[str]:
    """Top-level ISO-BMFF box types in file order (used for the ftyp / moov-before-mdat checks)."""
    boxes: List[str] = []
    total = path.stat().st_size
    with open(path, "rb") as fh:
        pos = 0
        while pos < total and len(boxes) < max_boxes:
            fh.seek(pos)
            header = fh.read(8)
            if len(header) < 8:
                break
            size, box_type = struct.unpack(">I4s", header)
            header_len = 8
            if size == 1:
                ext = fh.read(8)
                if len(ext) < 8:
                    break
                size = struct.unpack(">Q", ext)[0]
                header_len = 16
            elif size == 0:
                size = total - pos
            if size < header_len:
                raise ValidationError(f"{path.name}: corrupt MP4 box at byte {pos}")
            boxes.append(box_type.decode("latin-1"))
            pos += size
    return boxes


def _winget_ffprobe_paths() -> List[str]:
    roots: List[str] = []
    if os.environ.get("LOCALAPPDATA"):
        roots.append(os.environ["LOCALAPPDATA"])
    roots.extend(glob.glob(r"C:\Users\*\AppData\Local"))
    found: List[str] = []
    for root in roots:
        pattern = os.path.join(root, "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "ffmpeg-*", "bin",
                               "ffprobe.exe")
        found.extend(sorted(glob.glob(pattern), reverse=True))  # newest version first
    return found


def find_ffprobe_candidates() -> List[str]:
    candidates: List[str] = []
    if os.environ.get("FFPROBE"):
        candidates.append(os.environ["FFPROBE"])
    on_path = shutil.which("ffprobe")
    if on_path:
        candidates.append(on_path)
    if os.name == "nt":  # Pinokio's ffmpeg builds crash on this PC; the winget build is the fallback
        candidates.extend(_winget_ffprobe_paths())
    seen, unique = set(), []
    for c in candidates:
        key = os.path.normcase(os.path.abspath(c))
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique


def run_ffprobe(path: Path) -> Tuple[Optional[Dict[str, Any]], str]:
    """Returns (ffprobe JSON, exe) or (None, reason it was skipped)."""
    candidates = find_ffprobe_candidates()
    if not candidates:
        return None, "ffprobe not found on PATH or in the winget Gyan.FFmpeg folder"
    problems = []
    for exe in candidates:
        try:
            proc = subprocess.run([exe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams",
                                   str(path)], capture_output=True, timeout=60)
        except (OSError, subprocess.SubprocessError) as exc:
            problems.append(f"{exe}: {type(exc).__name__}")
            continue
        if proc.returncode != 0:
            problems.append(f"{exe}: exit code {proc.returncode}")
            continue
        try:
            data = json.loads(proc.stdout.decode("utf-8", "replace"))
        except ValueError:
            problems.append(f"{exe}: unreadable output")
            continue
        if isinstance(data, dict):
            return data, exe
    return None, "ffprobe failed (" + "; ".join(problems) + ")"


def _ratio(value: Any) -> Optional[float]:
    if value in (None, "", "0/0", "0:1", "N/A"):
        return None
    try:
        text = str(value).replace(":", "/")
        if "/" in text:
            num, den = text.split("/", 1)
            return float(num) / float(den) if float(den) else None
        return float(text)
    except (ValueError, ZeroDivisionError):
        return None


def _float(value: Any) -> Optional[float]:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _rotation(stream: Dict[str, Any]) -> int:
    rot = (stream.get("tags") or {}).get("rotate")
    for side in stream.get("side_data_list") or []:
        if "rotation" in side:
            rot = side["rotation"]
    try:
        return int(float(rot)) % 360 if rot is not None else 0
    except (TypeError, ValueError):
        return 0


def apply_probe(info: VideoInfo, data: Dict[str, Any], warnings: List[str]) -> None:
    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not (s.get("disposition") or {}).get("attached_pic")), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format") or {}
    if video is None:
        raise ValidationError(f"{Path(info.path).name}: no video stream found")
    info.duration_s = _float(fmt.get("duration")) or _float(video.get("duration"))
    info.width, info.height = _as_int(video.get("width")), _as_int(video.get("height"))
    info.rotation = _rotation(video)
    info.fps = _ratio(video.get("avg_frame_rate")) or _ratio(video.get("r_frame_rate"))
    info.video_codec = video.get("codec_name")
    info.video_bitrate = _as_int(video.get("bit_rate")) or _as_int(fmt.get("bit_rate"))
    if audio:
        info.audio_codec = audio.get("codec_name")
        info.audio_sample_rate = _as_int(audio.get("sample_rate"))

    if info.duration_s is not None:
        if info.duration_s < MIN_DURATION_S:
            raise ValidationError(f"video is {info.duration_s:.2f}s; Reels must be at least {MIN_DURATION_S:.0f}s")
        if info.duration_s > MAX_DURATION_S:
            raise ValidationError(f"video is {info.duration_s:.0f}s; Reels allow at most 15 minutes")
    else:
        warnings.append("ffprobe reported no duration; skipped the 3 s - 15 min check")

    if info.width and info.height:
        sar = _ratio(video.get("sample_aspect_ratio")) or 1.0
        disp_w, disp_h = info.width * sar, float(info.height)
        if info.rotation in (90, 270):
            disp_w, disp_h = disp_h, disp_w
        info.display_aspect = round(disp_w / disp_h, 4)
        if not (MIN_ASPECT <= info.display_aspect <= MAX_ASPECT):
            raise ValidationError(f"aspect ratio {info.display_aspect} is outside the Reels range 0.01:1 - 10:1")
        if abs(info.display_aspect - TARGET_ASPECT) / TARGET_ASPECT > ASPECT_TOLERANCE:
            warnings.append(f"video is not 9:16 (display {disp_w:.0f}x{disp_h:.0f}, ratio {info.display_aspect}); "
                            "Instagram may crop it or add blank space")
        if info.width > MAX_WIDTH:
            warnings.append(f"video is {info.width}px wide; the Reels spec allows at most {MAX_WIDTH} columns")
    else:
        warnings.append("ffprobe reported no frame size; skipped the aspect-ratio check")

    if info.fps and not (MIN_FPS - 0.5 <= info.fps <= MAX_FPS + 0.5):
        warnings.append(f"frame rate {info.fps:.2f} fps is outside the Reels spec ({MIN_FPS:.0f}-{MAX_FPS:.0f} fps)")
    if info.video_codec and info.video_codec.lower() not in GOOD_VIDEO_CODECS:
        warnings.append(f"video codec {info.video_codec} is not H.264/HEVC as the Reels spec requires")
    if info.video_bitrate and info.video_bitrate > MAX_VIDEO_BITRATE:
        warnings.append(f"video bitrate {info.video_bitrate / 1e6:.1f} Mbps is above the 25 Mbps Reels maximum")
    if info.audio_codec and info.audio_codec.lower() != "aac":
        warnings.append(f"audio codec {info.audio_codec} is not AAC as the Reels spec requires")
    if info.audio_sample_rate and info.audio_sample_rate > MAX_AUDIO_SAMPLE_RATE:
        warnings.append(f"audio sample rate {info.audio_sample_rate} Hz is above the 48 kHz Reels maximum")


def validate_video(path_str: str, warnings: List[str]) -> VideoInfo:
    path = Path(path_str)
    if not path.exists():
        raise ValidationError(f"video not found: {path}")
    if not path.is_file():
        raise ValidationError(f"not a file: {path}")
    if path.suffix.lower() != ".mp4":
        raise ValidationError(f"expected an .mp4 file, got {path.suffix or '(no extension)'}: {path}")
    size = path.stat().st_size
    if size == 0:
        raise ValidationError(f"video file is empty: {path}")
    if size > MAX_FILE_BYTES:
        raise ValidationError(f"video is {size / 1e6:.1f} MB; Reels allow at most 300 MB")
    boxes = scan_mp4_boxes(path)
    if not boxes or boxes[0] != "ftyp":
        raise ValidationError(f"{path.name} does not start with an MP4 'ftyp' box; is it really an MP4?")
    if "moov" not in boxes:
        raise ValidationError(f"{path.name} has no 'moov' box (incomplete or corrupt render?)")
    if "mdat" in boxes and boxes.index("mdat") < boxes.index("moov"):
        warnings.append("the MP4's moov atom comes after the media data; Meta's spec wants it at the front. "
                        "Fix without re-encoding: ffmpeg -i in.mp4 -c copy -movflags +faststart out.mp4")
    info = VideoInfo(path=str(path.resolve()), size_bytes=size, mp4_boxes=boxes)
    data, how = run_ffprobe(path)
    if data is None:
        warnings.append(f"{how}; skipped the duration and aspect-ratio checks")
        return info
    info.probed_with = how
    apply_probe(info, data, warnings)
    return info


# ---- option validation ---------------------------------------------------------------------
def _norm_username(name: str) -> str:
    return name.strip().lstrip("@").strip()


def validate_options(args: argparse.Namespace, warnings: List[str]) -> PublishOptions:
    caption = args.caption
    if args.caption_file:
        try:
            caption = Path(args.caption_file).read_text(encoding="utf-8-sig")
        except OSError as exc:
            raise ValidationError(f"cannot read --caption-file: {exc}") from exc
    caption = caption.strip() if caption else None
    if caption:
        if len(caption) > CAPTION_MAX_CHARS:
            raise ValidationError(f"caption is {len(caption)} characters; Instagram allows {CAPTION_MAX_CHARS}")
        hashtags = re.findall(r"(?<![\w#])#\w+", caption)
        mentions = re.findall(r"(?<![\w@])@[\w.]+", caption)
        if len(hashtags) > CAPTION_MAX_HASHTAGS:
            raise ValidationError(f"caption has {len(hashtags)} hashtags; Instagram allows {CAPTION_MAX_HASHTAGS}")
        if len(mentions) > CAPTION_MAX_MENTIONS:
            raise ValidationError(f"caption has {len(mentions)} @mentions; Instagram allows {CAPTION_MAX_MENTIONS}")

    collaborators: List[str] = []
    for raw in args.collaborator or []:
        for name in raw.split(","):
            name = _norm_username(name)
            if not name:
                continue
            if not USERNAME_RE.match(name):
                raise ValidationError(f"not a valid Instagram username: {name!r}")
            if name.lower() not in {c.lower() for c in collaborators}:
                collaborators.append(name)
    if len(collaborators) > MAX_COLLABORATORS:
        raise ValidationError(f"{len(collaborators)} collaborators given; Reels allow at most {MAX_COLLABORATORS}")

    if args.thumb_offset is not None and args.thumb_offset < 0:
        raise ValidationError("--thumb-offset must be >= 0 milliseconds")
    for flag, value in (("--cover-url", args.cover_url), ("--video-url", args.video_url)):
        if value and not re.match(r"^https://[^\s/]+/\S*$", value):
            raise ValidationError(f"{flag} must be a public https:// URL")
    if args.cover_url and args.thumb_offset is not None:
        warnings.append("both --cover-url and --thumb-offset given; Instagram uses cover_url and ignores thumb_offset")

    expect = _norm_username(args.expect_username) if args.expect_username else None
    if expect is not None and not USERNAME_RE.match(expect):
        raise ValidationError(f"--expect-username is not a valid Instagram username: {args.expect_username!r}")
    if expect and expect.lower() in {c.lower() for c in collaborators}:
        raise ValidationError(f"@{expect} is the posting account; it cannot also be a collaborator")
    return PublishOptions(caption=caption, collaborators=collaborators, share_to_feed=args.share_to_feed,
                          thumb_offset=args.thumb_offset, cover_url=args.cover_url, video_url=args.video_url,
                          ai_generated=args.ai_generated, expect_username=expect)


# ---- API steps -----------------------------------------------------------------------------
def _first_row(payload: Dict[str, Any]) -> Dict[str, Any]:
    data = payload.get("data")
    if isinstance(data, list) and data and isinstance(data[0], dict):
        return data[0]
    return payload


def get_me(client: GraphClient) -> Dict[str, Any]:
    me = _first_row(client.get("me", {"fields": ME_FIELDS}, what="token check (GET /me)"))
    if not me.get("username"):
        raise ApiError("GET /me returned no username; is IG_ACCESS_TOKEN an Instagram User access token "
                       "from Business Login for Instagram?")
    return me


def get_ig_user(client: GraphClient, ig_user_id: str) -> Dict[str, Any]:
    """facebook variant: the account check reads the IG User node itself (not /me, which is the FB user)."""
    node = client.get(ig_user_id, {"fields": IG_USER_FIELDS}, what=f"account check (GET /{ig_user_id})")
    if not node.get("username"):
        raise ApiError(f"GET /{ig_user_id} returned no username; is IG_USER_ID the Page's "
                       "instagram_business_account id, and can this token see that account?")
    return {"username": node.get("username"), "user_id": str(node.get("id") or ig_user_id), "id": node.get("id")}


def get_identity(client: GraphClient, cfg: Config) -> Dict[str, Any]:
    if cfg.login == LOGIN_FACEBOOK:
        if not cfg.user_id:
            raise ConfigError("IG_USER_ID is required with IG_LOGIN=facebook; run --verify-only to list your Pages "
                              "and their linked Instagram account ids")
        return get_ig_user(client, cfg.user_id)
    return get_me(client)


def check_identity(me: Dict[str, Any], expect_username: Optional[str], cfg_user_id: Optional[str]) -> None:
    actual = str(me.get("username"))
    if expect_username and actual.casefold() != expect_username.casefold():
        raise SafetyError(f"the token's Instagram account is @{actual}, not @{expect_username}; refusing to "
                          "continue. Nothing was written.")
    if cfg_user_id and cfg_user_id not in {str(me.get("user_id") or ""), str(me.get("id") or "")}:
        raise SafetyError(f"IG_USER_ID {cfg_user_id} does not match the token's account "
                          f"(@{actual}, user_id {me.get('user_id')}); refusing to continue. Nothing was written.")


def fb_permissions(client: GraphClient) -> Dict[str, str]:
    """facebook: {permission: status} for a User token (GET /me/permissions). Raises ApiError for Page tokens."""
    resp = client.get("me/permissions", None, what="permission check (GET /me/permissions)")
    return {str(p.get("permission")): str(p.get("status")) for p in resp.get("data") or [] if p.get("permission")}


def fb_list_pages(client: GraphClient) -> List[Dict[str, Any]]:
    """facebook: Pages the token can use, with their linked Instagram accounts. Never asks for Page tokens."""
    try:
        resp = client.get("me/accounts", {"fields": PAGES_FIELDS}, what="Page list (GET /me/accounts)")
        rows = resp.get("data") or []
    except ApiError as exc:
        # A Page access token is the Page itself: /me/accounts does not exist for it.
        log(f"GET /me/accounts failed ({exc}); trying the token as a Page token")
        rows = [client.get("me", {"fields": "id," + PAGES_FIELDS}, what="Page check (GET /me)")]
    pages = []
    for row in rows:
        iga = row.get("instagram_business_account") or {}
        pages.append({"page_id": row.get("id"), "page_name": row.get("name"),
                      "ig_user_id": iga.get("id"), "ig_username": iga.get("username")})
    return pages


def fb_debug_token(client: GraphClient, cfg: Config) -> Optional[Dict[str, Any]]:
    """facebook + FB_APP_ID/FB_APP_SECRET: token type, validity, expiry and scopes via GET /debug_token."""
    if not (cfg.fb_app_id and cfg.fb_app_secret):
        return None
    resp = client.get_url(graph_url(cfg.api_version, "debug_token", cfg.host),
                          {"input_token": cfg.token, "access_token": f"{cfg.fb_app_id}|{cfg.fb_app_secret}"},
                          what="token debug (GET /debug_token)")
    data = resp.get("data") or {}
    expires = _as_int(data.get("expires_at"))
    return {"type": data.get("type"), "is_valid": data.get("is_valid"), "scopes": data.get("scopes") or [],
            "expires_at": (None if not expires else
                           _dt.datetime.fromtimestamp(expires, _dt.timezone.utc).isoformat(timespec="seconds")),
            "never_expires": expires == 0, "app_id": data.get("app_id")}


def token_days_left(expires_at: Optional[str]) -> Optional[float]:
    if not expires_at:
        return None
    try:
        when = _dt.datetime.fromisoformat(expires_at)
    except ValueError:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=_dt.timezone.utc)
    return (when - _dt.datetime.now(_dt.timezone.utc)).total_seconds() / 86400


def refresh_token(client: GraphClient, cfg: Config) -> Dict[str, Any]:
    """Ask Meta for a new long-lived token. Returns {"access_token", "expires_in"}; never logs the values."""
    if cfg.login == LOGIN_INSTAGRAM:
        resp = client.get_url(IG_REFRESH_URL, {"grant_type": "ig_refresh_token", "access_token": cfg.token},
                              what="token refresh (ig_refresh_token)")
    else:
        if not (cfg.fb_app_id and cfg.fb_app_secret):
            raise ConfigError("IG_LOGIN=facebook needs FB_APP_ID and FB_APP_SECRET in the env file to refresh "
                              "(App Dashboard > App settings > Basic). Or renew by hand: Graph API Explorer > "
                              "Generate Access Token, then Access Token Debugger > Extend Access Token.")
        resp = client.get_url(graph_url(cfg.api_version, "oauth/access_token", cfg.host),
                              {"grant_type": "fb_exchange_token", "client_id": cfg.fb_app_id,
                               "client_secret": cfg.fb_app_secret, "fb_exchange_token": cfg.token},
                              what="token exchange (fb_exchange_token)")
    new_token = resp.get("access_token")
    if not new_token or not isinstance(new_token, str):
        raise ApiError("the token endpoint returned no access_token")
    REDACT.add(new_token)
    return {"access_token": new_token, "expires_in": _as_int(resp.get("expires_in"))}


def get_publishing_limit(client: GraphClient, ig_user_id: str) -> Dict[str, Any]:
    row = _first_row(client.get(f"{ig_user_id}/content_publishing_limit", {"fields": LIMIT_FIELDS},
                                what="publishing limit check"))
    config = row.get("config") or {}
    return {"quota_usage": _as_int(row.get("quota_usage")), "quota_total": _as_int(config.get("quota_total")),
            "quota_duration": _as_int(config.get("quota_duration"))}


def _param_hints(exc: ApiError, params: Dict[str, str], login: str = LOGIN_INSTAGRAM) -> List[str]:
    text = str(exc).lower()
    hints = []
    if login == LOGIN_INSTAGRAM:
        if "collaborators" in params and ("collab" in text or exc.code == 100):
            hints.append("The request included collaborators=" + params["collaborators"] + ". Meta documents "
                         "collaborators as 'Facebook Login for Business only', so the Instagram Login API may "
                         "have rejected it. Nothing was published. Switch to IG_LOGIN=facebook (see "
                         "SETUP-instagram.md), or post without --collaborator and invite them in the app.")
        if "upload_type" in params and ("upload_type" in text or "resumable" in text or exc.code == 100):
            hints.append("Meta documents upload_type=resumable (local file upload) as 'Facebook Login for "
                         "Business only'. If that is what was rejected, use IG_LOGIN=facebook, or host the MP4 "
                         "at a public HTTPS URL and pass --video-url URL.")
    elif "collaborators" in params and "collab" in text:
        hints.append("Meta rejected collaborators=" + params["collaborators"] + ": check the username is right "
                     "and that the account allows collaborator tags. Nothing was published.")
    if "share_to_feed" in text:
        hints.append("share_to_feed is not in the resumable upload's documented parameter list; Meta rejected it. "
                     "Run without --share-to-feed/--no-share-to-feed.")
    if exc.code == 10 or exc.code == 200 or "permission" in text:
        hints.append("The token needs " + ("instagram_basic, instagram_content_publish and pages_read_engagement "
                                           "(run --verify-only to see what it has)." if login == LOGIN_FACEBOOK
                                           else "instagram_business_basic and instagram_business_content_publish."))
    return hints


def create_container(client: GraphClient, ig_user_id: str, params: Dict[str, str],
                     login: str = LOGIN_INSTAGRAM) -> Dict[str, Any]:
    try:
        resp = client.post(f"{ig_user_id}/media", params, what="create Reels container")
    except ApiError as exc:
        hints = _param_hints(exc, params, login)
        if hints:
            raise ApiError(f"{exc}\n  " + "\n  ".join(hints), http_status=exc.http_status, code=exc.code,
                           subcode=exc.subcode) from exc
        raise
    if not resp.get("id"):
        raise ApiError(f"create Reels container returned no id: {resp}")
    return resp


def upload_video(client: GraphClient, container: Dict[str, Any], video: VideoInfo, warnings: List[str]) -> str:
    url = rupload_url(client.version, str(container["id"]))
    uri = container.get("uri")
    if uri:
        parts = urlsplit(str(uri))
        if parts.scheme == "https" and parts.hostname in ALLOWED_UPLOAD_HOSTS:
            url = str(uri)
        else:  # never send the token to an unexpected host
            warnings.append(f"ignored the container's upload uri on unexpected host {parts.hostname!r}; "
                            f"used the documented {url}")
    resp = client.upload(url, Path(video.path), video.size_bytes, what="video upload (rupload)")
    if resp.get("success") is not True:
        raise ApiError(f"video upload did not report success: {resp}")
    return url


def _container_error_text(status: Dict[str, Any]) -> str:
    text = str(status.get("status") or "no details")
    match = re.search(r"\b(22070\d\d)\b", text)
    hint = CONTAINER_ERROR_HINTS.get(match.group(1)) if match else None
    return f"container processing failed (status_code=ERROR): {text}" + (f". Hint: {hint}" if hint else "")


def wait_for_container(client: GraphClient, container_id: str, *, timeout: float, interval: float,
                       max_interval: float = 30.0) -> Dict[str, Any]:
    deadline = _monotonic() + timeout
    delay, last = max(1.0, interval), None
    while True:
        status = None
        try:
            status = client.get(container_id, {"fields": CONTAINER_FIELDS}, what="container status")
        except ApiError as exc:
            if not exc.transient:
                raise
            log(f"status check failed ({exc}); still polling")
        if status is not None:
            code = str(status.get("status_code") or "").upper()
            if code != last:
                log(f"container {container_id}: {code or 'UNKNOWN'}"
                    + (f" ({status.get('status')})" if status.get("status") and code != "FINISHED" else ""))
                last = code
            if code == "FINISHED":
                return status
            if code == "ERROR":
                raise ContainerError(_container_error_text(status))
            if code == "EXPIRED":
                raise ContainerError(f"container {container_id} EXPIRED (not published within 24 h). Run again.")
            if code == "PUBLISHED":
                raise ContainerError(f"container {container_id} is already PUBLISHED; refusing to publish it again")
        remaining = deadline - _monotonic()
        if remaining <= 0:
            raise ContainerError(f"timed out after {timeout:.0f}s waiting for container {container_id} to finish "
                                 f"processing (last status {last or 'unknown'}). Nothing was published; the "
                                 "container expires by itself within 24 h.")
        _sleep(min(delay, remaining))
        delay = min(delay * 1.5, max_interval)


def _parse_ig_time(value: Any) -> Optional[float]:
    try:
        return _dt.datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%S%z").timestamp()
    except (TypeError, ValueError):
        return None


def _find_recent_media(client: GraphClient, ig_user_id: str, since_epoch: float) -> Optional[Dict[str, Any]]:
    try:
        resp = client.get(f"{ig_user_id}/media", {"fields": "id,permalink,timestamp", "limit": "5"},
                          what="recent media lookup")
    except ApiError as exc:
        log(f"could not list recent media: {exc}")
        return None
    for item in resp.get("data") or []:
        ts = _parse_ig_time(item.get("timestamp"))
        if item.get("id") and ts is not None and ts >= since_epoch - 120:
            return item
    return None


def _resolve_ambiguous_publish(client: GraphClient, ig_user_id: str, container_id: str,
                               started_epoch: float) -> Any:
    """After a publish call that may or may not have gone through: 'retry', a media dict, or None."""
    log("the publish response was lost or failed server-side; checking the container before doing anything")
    _sleep(30)
    finished_seen = 0
    for _ in range(6):
        try:
            status = client.get(container_id, {"fields": CONTAINER_FIELDS}, what="container status after publish")
            code = str(status.get("status_code") or "").upper()
        except ApiError as exc:
            log(f"status check failed: {exc}")
            code = ""
        if code == "PUBLISHED":
            media = _find_recent_media(client, ig_user_id, started_epoch)
            return dict(media, _recovered=True) if media else None
        if code == "FINISHED":
            finished_seen += 1
            if finished_seen >= 2:  # two calm FINISHED readings 20 s apart: it did not publish
                return "retry"
        elif code in ("ERROR", "EXPIRED"):
            raise ContainerError(f"container {container_id} is {code} after the publish attempt; nothing was published")
        _sleep(20)
    return None


def publish_container(client: GraphClient, ig_user_id: str, container_id: str, *, poll_timeout: float,
                      poll_interval: float) -> Dict[str, Any]:
    """POST media_publish. Only retried when the failure proves nothing was published."""
    started = time.time()
    safe_retries = not_ready = ambiguous = 0
    while True:
        try:
            return client.post(f"{ig_user_id}/media_publish", {"creation_id": container_id},
                               what="publish (media_publish)", retry=False)
        except ApiError as exc:
            if exc.network and exc.connect_failed and safe_retries < 3:  # never reached Meta
                safe_retries += 1
                _sleep(_backoff_delay(safe_retries))
                continue
            if (exc.code == 9007 or exc.subcode == 2207027) and not_ready < 5:  # "not ready for publishing"
                not_ready += 1
                log("Meta says the media is not ready yet; waiting for the container again")
                wait_for_container(client, container_id, timeout=poll_timeout, interval=poll_interval)
                continue
            if exc.subcode == 2207008 and safe_retries < 2:  # documented "try again 1-2 times"
                safe_retries += 1
                _sleep(30)
                continue
            if exc.code in RATE_LIMIT_CODES and safe_retries < 2:  # throttled requests are not executed
                safe_retries += 1
                _sleep(_backoff_delay(safe_retries, rate_limited=True, retry_after=exc.retry_after))
                continue
            if exc.network or (exc.http_status or 0) >= 500:
                outcome = _resolve_ambiguous_publish(client, ig_user_id, container_id, started)
                if outcome == "retry" and ambiguous < 2:
                    ambiguous += 1
                    continue
                if isinstance(outcome, dict):
                    return outcome
                raise PublishUnknownError(
                    f"{exc}\n  The publish outcome is UNKNOWN: the post may be live. Check the account in the "
                    f"Instagram app before running again (container {container_id}).") from exc
            raise


def verify_collaborators(client: GraphClient, media_id: str, wanted: List[str]) -> Tuple[str, Dict[str, Any], Optional[str]]:
    """Returns (status, invites, problem). status: invited | missing | unverified."""
    found: Dict[str, Any] = {}
    for attempt in range(2):
        try:
            resp = client.get(f"{media_id}/collaborators", None, what="collaborator check")
        except ApiError as exc:
            return "unverified", {}, (f"could not read the collaborators back ({exc}); Meta documents that edge for "
                                      "Facebook Login only. Open the post in the Instagram app and check that "
                                      + ", ".join("@" + w for w in wanted) + " was invited.")
        found = {str(u.get("username", "")).lower(): u.get("invite_status") for u in resp.get("data") or []}
        missing = [w for w in wanted if w.lower() not in found]
        if not missing:
            return "invited", {w: found[w.lower()] for w in wanted}, None
        if attempt == 0:
            _sleep(5)
    return "missing", {w: found.get(w.lower()) for w in wanted if w.lower() in found}, (
        "the post is live but Instagram did not attach collaborator(s) " + ", ".join("@" + m for m in missing)
        + " (the collaborator may not allow collaborator tags, or the API dropped the parameter). "
        "Invite them by hand: post > ... > Edit > Tag people > Invite collaborator.")


# ---- dry-run plan --------------------------------------------------------------------------
def build_plan(cfg: Config, opts: PublishOptions, video: Optional[VideoInfo], args: argparse.Namespace) -> List[Dict[str, Any]]:
    tok = mask_token(cfg.token)
    uid = cfg.user_id or "<IG_USER_ID>"
    ver, host = cfg.api_version, cfg.host
    plan: List[Dict[str, Any]] = []

    def url(path):
        return graph_url(ver, path, host)

    def step(method, url, *, params=None, form=None, headers=None, body=None, note=None):
        plan.append({k: v for k, v in (("method", method), ("url", url), ("params", params), ("form", form),
                                       ("headers", headers or {"Authorization": f"Bearer {tok}"}),
                                       ("body", body), ("note", note)) if v is not None})

    expect = opts.expect_username or "<--expect-username missing>"
    if cfg.login == LOGIN_FACEBOOK:
        step("GET", url(uid), params={"fields": IG_USER_FIELDS}, note=f"abort unless username == {expect!r}")
    else:
        step("GET", url("me"), params={"fields": ME_FIELDS},
             note=f"abort unless username == {expect!r} and user_id == {uid}")
    step("GET", url(f"{uid}/content_publishing_limit"), params={"fields": LIMIT_FIELDS},
         note="abort if quota_usage >= quota_total")
    form = build_container_params(opts, cfg.login)
    step("POST", url(f"{uid}/media"), form=form,
         note="returns the container id (and an upload uri)"
              + ("" if "share_to_feed" in form else "; share_to_feed is not sent (not a documented "
                                                       "resumable-upload parameter), Instagram's default applies"))
    if not opts.video_url:
        size = video.size_bytes if video else 0
        step("POST", rupload_url(ver, "<CONTAINER_ID>"),
             headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)},
             body=f"{size} bytes from {video.path if video else '<video>'}",
             note="the container's returned uri is used instead when its host is rupload.facebook.com")
    step("GET", url("<CONTAINER_ID>"), params={"fields": CONTAINER_FIELDS},
         note=f"repeated (every {args.poll_interval:g}s growing to 30s, up to {args.poll_timeout:g}s) until "
              "FINISHED; ERROR/EXPIRED abort")
    step("POST", url(f"{uid}/media_publish"), form={"creation_id": "<CONTAINER_ID>"},
         note="never blindly retried (a retry could post twice)")
    step("GET", url("<MEDIA_ID>"), params={"fields": MEDIA_FIELDS[cfg.login]}, note="reads back the permalink")
    if opts.collaborators:
        step("GET", url("<MEDIA_ID>/collaborators"),
             note="confirms the collaborator invite(s): " + ", ".join("@" + c for c in opts.collaborators))
    return plan


def _print_plan(plan: List[Dict[str, Any]]) -> None:
    log(f"DRY RUN: no network calls are made. A real run would send these {len(plan)} requests:")
    for i, s in enumerate(plan, 1):
        url = s["url"] + ("?" + urlencode(s["params"], safe=",") if s.get("params") else "")
        lines = [f"  {i}. {s['method']} {url}"]
        lines += [f"       header {k}: {v}" for k, v in s.get("headers", {}).items()]
        lines += [f"       form   {k}={v}" for k, v in (s.get("form") or {}).items()]
        if s.get("body"):
            lines.append(f"       body   {s['body']}")
        if s.get("note"):
            lines.append(f"       -> {s['note']}")
        log("\n".join(lines))


# ---- CLI -----------------------------------------------------------------------------------
class _Parser(argparse.ArgumentParser):
    def error(self, message: str):  # raise instead of sys.exit so a JSON result is still written
        raise UsageError(f"{self.prog}: {message}")


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(prog="ig_publish.py", description="Publish a local MP4 as an Instagram Reel through Meta's "
                "Instagram API. IG_LOGIN=facebook (default, graph.facebook.com) or instagram (graph.instagram.com).",
                epilog="Long-lived tokens (facebook): --refresh-token exchanges the current token with "
                "grant_type=fb_exchange_token when FB_APP_ID and FB_APP_SECRET are in the env file. Without them: "
                "Graph API Explorer > your app > Generate Access Token (instagram_basic, instagram_content_publish, "
                "pages_read_engagement, pages_show_list) > Access Token Debugger > Extend Access Token, then paste "
                "it into the env file yourself. User tokens last ~60 days; a Page token fetched with a long-lived "
                "User token does not expire. Exit codes: 0 ok, 1 failed (nothing posted), 2 bad input, "
                "3 posted but check it (do not re-run), 4 outcome unknown (do not re-run). Full notes: module "
                "docstring and workflow/SETUP-instagram.md.", formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video", nargs="?", metavar="VIDEO.mp4", help="local .mp4 to publish (optional with --verify-only)")
    cap = p.add_mutually_exclusive_group()
    cap.add_argument("--caption", help="caption text (default: none)")
    cap.add_argument("--caption-file", metavar="PATH", help="read the caption from a UTF-8 text file")
    p.add_argument("--collaborator", action="append", default=[], metavar="USERNAME",
                   help="collaborator username; repeat the flag (or comma-separate) for up to 3")
    p.add_argument("--expect-username", metavar="NAME",
                   help="required to publish: abort unless the token's account has this username")
    feed = p.add_mutually_exclusive_group()
    feed.add_argument("--share-to-feed", dest="share_to_feed", action="store_const", const=True, default=None,
                      help="send share_to_feed=true explicitly (facebook + local upload: undocumented, see notes)")
    feed.add_argument("--no-share-to-feed", dest="share_to_feed", action="store_const", const=False,
                      help="Reels tab only (share_to_feed=false)")
    p.add_argument("--thumb-offset", type=int, metavar="MS", help="cover frame position in milliseconds")
    p.add_argument("--cover-url", metavar="URL", help="public https JPEG for the Reels cover (wins over --thumb-offset)")
    p.add_argument("--video-url", metavar="URL",
                   help="fallback: let Meta fetch the video from this public https URL instead of uploading "
                        "the local file (the file is still validated)")
    p.add_argument("--ai-generated", action="store_true", help="send is_ai_generated=true (Meta's AI label)")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="validate and print the requests; no network calls")
    mode.add_argument("--verify-only", action="store_true",
                      help="check config, token, username, permissions and publishing limit (GET calls only); "
                           "facebook: lists your Pages' Instagram account ids when IG_USER_ID is missing")
    mode.add_argument("--refresh-token", action="store_true",
                      help="get a new long-lived token and rewrite IG_ACCESS_TOKEN in the env file (publishes nothing)")
    p.add_argument("--result-json", metavar="PATH", help="also write the JSON result here")
    p.add_argument("--env-file", metavar="PATH", help=r"credentials file (default %%USERPROFILE%%\.nokkomo\instagram.env)")
    p.add_argument("--poll-timeout", type=float, default=600.0, metavar="SEC",
                   help="max seconds to wait for processing (default 600)")
    p.add_argument("--poll-interval", type=float, default=10.0, metavar="SEC",
                   help="first status-poll interval; grows to 30 s (default 10)")
    p.add_argument("--max-retries", type=int, default=4, metavar="N",
                   help="retries for transient HTTP errors per request (default 4)")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _prescan_result_json(argv: List[str]) -> Optional[str]:
    for i, a in enumerate(argv):
        if a == "--result-json" and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith("--result-json="):
            return a.split("=", 1)[1]
    return None


def _new_result() -> Dict[str, Any]:
    return {"ok": False, "published": False, "retry_safe": True, "mode": None, "timestamp": _now_iso(),
            "username": None, "ig_user_id": None, "account_type": None, "container_id": None, "media_id": None,
            "permalink": None, "shortcode": None, "published_at": None, "collaborators": [], "collaborators_status": "not_requested",
            "collaborator_invites": {}, "caption": None, "share_to_feed": None, "thumb_offset_ms": None,
            "cover_url": None, "video_url": None, "video": None, "publishing_limit": None,
            "login": None, "api_host": None, "api_version": None, "warnings": [], "issues": [], "error": None,
            "exit_code": None, "script_version": __version__}


def _write_result_file(result: Dict[str, Any], path: str) -> bool:
    try:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(target.name + ".tmp")
        tmp.write_text(REDACT(json.dumps(result, indent=2, ensure_ascii=False)) + "\n", encoding="utf-8")
        os.replace(tmp, target)
        return True
    except OSError as exc:
        log(f"ERROR: could not write --result-json {path}: {exc}")
        return False


def _setup_streams() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass


def _describe_video(v: VideoInfo) -> str:
    parts = [f"{Path(v.path).name}", f"{v.size_bytes:,} bytes"]
    if v.duration_s is not None:
        parts.append(f"{v.duration_s:.2f}s")
    if v.width and v.height:
        parts.append(f"{v.width}x{v.height} (aspect {v.display_aspect})")
    if v.fps:
        parts.append(f"{v.fps:.2f} fps")
    if v.video_codec:
        parts.append(f"{v.video_codec}/{v.audio_codec or 'no audio'}")
    return ", ".join(parts)


def run(args: argparse.Namespace, result: Dict[str, Any]) -> int:
    warnings: List[str] = result["warnings"]
    mode = ("dry-run" if args.dry_run else "verify-only" if args.verify_only
            else "refresh-token" if args.refresh_token else "publish")
    result["mode"] = mode
    if mode in ("dry-run", "publish") and not args.video:
        raise UsageError("VIDEO.mp4 is required (only --verify-only and --refresh-token run without it)")
    if args.poll_timeout <= 0 or args.poll_interval <= 0:
        raise UsageError("--poll-timeout and --poll-interval must be positive")

    opts = validate_options(args, warnings)
    if mode == "publish" and not opts.expect_username:
        raise UsageError("--expect-username NAME is required to publish (safety check against the wrong account)")

    cfg = load_config(args.env_file, require_user_id=mode in ("dry-run", "publish"))
    feed = share_to_feed_param(opts, cfg.login)
    result.update(login=cfg.login, api_host=cfg.host, api_version=cfg.api_version)
    if mode != "refresh-token":
        result.update(collaborators=opts.collaborators, caption=opts.caption,
                      share_to_feed=None if feed is None else feed == "true", thumb_offset_ms=opts.thumb_offset,
                      cover_url=opts.cover_url, video_url=opts.video_url,
                      collaborators_status="not_requested" if not opts.collaborators else "not_checked")
    log(f"config: IG_LOGIN={cfg.login}, token {mask_token(cfg.token)} ({cfg.sources.get('IG_ACCESS_TOKEN')}), "
        f"IG_USER_ID {cfg.user_id or '(not set)'}, API {cfg.host}/{cfg.api_version}")
    days = token_days_left(cfg.token_expires_at)
    if days is not None and mode != "refresh-token":
        result["token_expires_at"] = cfg.token_expires_at
        if days < 0:
            warnings.append(f"IG_TOKEN_EXPIRES_AT says the token expired {-days:.0f} days ago; get a new one "
                            "(see SETUP-instagram.md)")
        elif days < TOKEN_WARN_DAYS:
            warnings.append(f"the access token expires in {days:.0f} days; run --refresh-token soon")

    if mode == "refresh-token":
        client = GraphClient(cfg.token, cfg.api_version, max_retries=args.max_retries, host=cfg.host)
        try:
            return _run_refresh(client, cfg, opts, args, result)
        finally:
            client.close()

    video: Optional[VideoInfo] = None
    if args.video:
        video = validate_video(args.video, warnings)
        result["video"] = asdict(video)
        log(f"video OK: {_describe_video(video)}")
        if opts.thumb_offset is not None and video.duration_s is not None \
                and opts.thumb_offset >= video.duration_s * 1000:
            raise ValidationError(f"--thumb-offset {opts.thumb_offset} ms is not inside the "
                                  f"{video.duration_s * 1000:.0f} ms video")
    if mode != "verify-only":
        if cfg.login == LOGIN_INSTAGRAM and opts.collaborators:
            warnings.append("collaborators requested with IG_LOGIN=instagram: Meta documents collaborator tagging "
                            "as Facebook Login only; this run sends it anyway and checks the result")
        if cfg.login == LOGIN_INSTAGRAM and not opts.video_url:
            warnings.append("local upload with IG_LOGIN=instagram uses upload_type=resumable, which Meta documents "
                            "for Facebook Login apps; if Meta rejects it, use IG_LOGIN=facebook or --video-url")
        if cfg.login == LOGIN_FACEBOOK and not opts.video_url and opts.share_to_feed is not None:
            warnings.append("share_to_feed is not in the documented resumable-upload parameters; sending it "
                            "because it was asked for explicitly")
    for w in warnings:
        log(f"WARNING: {w}")
    if mode != "verify-only" and feed is None:
        log("note: share_to_feed is not sent (not a documented resumable-upload parameter); Instagram's default applies")

    if mode == "dry-run":
        plan = build_plan(cfg, opts, video, args)
        result["planned_requests"] = plan
        _print_plan(plan)
        if not opts.expect_username:
            raise UsageError("dry run OK, but a real publish needs --expect-username NAME")
        result["ok"] = True
        log("dry run OK: nothing was sent")
        return EXIT_OK

    client = GraphClient(cfg.token, cfg.api_version, max_retries=args.max_retries, host=cfg.host)
    try:
        if mode == "verify-only":
            return _run_verify(client, cfg, opts, result)
        return _run_online(client, cfg, opts, video, args, result)
    finally:
        client.close()


def _check_limit(client: GraphClient, ig_user_id: str, result: Dict[str, Any], *, strict: bool) -> None:
    warnings = result["warnings"]
    try:
        limit = get_publishing_limit(client, ig_user_id)
    except ApiError as exc:
        if strict:
            raise
        warnings.append(f"could not read the publishing limit ({exc}); continuing, Meta enforces it at publish")
        log(f"WARNING: {warnings[-1]}")
        return
    result["publishing_limit"] = limit
    log(f"publishing limit: {limit['quota_usage']} of {limit['quota_total']} used in the last "
        f"{(limit['quota_duration'] or 86400) // 3600} h")
    if limit["quota_usage"] is not None and limit["quota_total"] and limit["quota_usage"] >= limit["quota_total"]:
        raise SafetyError(f"the 24 h publishing limit is used up ({limit['quota_usage']}/{limit['quota_total']}); "
                          "nothing was written. Try again later.")


def _identity_ok(me: Dict[str, Any], cfg: Config, opts: PublishOptions, result: Dict[str, Any]) -> str:
    """Runs the account safety checks and records the account; returns the IG user id to publish to."""
    check_identity(me, opts.expect_username, cfg.user_id)
    ig_user_id = cfg.user_id or str(me.get("user_id") or "")
    result.update(username=me.get("username"), ig_user_id=ig_user_id, account_type=me.get("account_type"))
    log(f"account OK: @{me.get('username')} (IG_USER_ID {ig_user_id}"
        + (f", {me.get('account_type')}" if me.get("account_type") else "") + ")"
        + (", matches --expect-username" if opts.expect_username else ""))
    if str(me.get("account_type") or "").upper() not in {"", "BUSINESS", "MEDIA_CREATOR"}:
        result["warnings"].append(f"account_type is {me.get('account_type')}; publishing needs a professional "
                                  "(Business or Creator) account")
    if any(c.lower() == str(me.get("username")).lower() for c in opts.collaborators):
        raise ValidationError(f"@{me.get('username')} is the posting account; it cannot also be a collaborator")
    if not ig_user_id:
        raise ApiError("the account check returned no user id; set IG_USER_ID")
    return ig_user_id


def _run_verify(client: GraphClient, cfg: Config, opts: PublishOptions, result: Dict[str, Any]) -> int:
    """GET-only checks. facebook: permissions, Page discovery and token expiry too."""
    warnings: List[str] = result["warnings"]
    problems: List[str] = []

    def warn(msg: str) -> None:
        warnings.append(msg)
        log(f"WARNING: {msg}")

    ig_user_id = cfg.user_id
    if cfg.login == LOGIN_FACEBOOK:
        log("checking the token's permissions (GET /me/permissions)")
        try:
            perms = fb_permissions(client)
        except ApiError as exc:
            perms = None
            warn(f"could not list the token's permissions ({exc}); fine for a Page token, otherwise check the token")
        if perms is not None:
            granted = sorted(p for p, s in perms.items() if s == "granted")
            result["permissions"] = granted
            log("permissions granted: " + (", ".join(granted) or "(none)"))
            missing = [p for p in FB_REQUIRED_PERMISSIONS if perms.get(p) != "granted"]
            if missing:
                problems.append("the token is missing required permission(s) " + ", ".join(missing)
                                + ": generate a new token with them ticked")
            for p in FB_HELPFUL_PERMISSIONS:
                if perms.get(p) != "granted":
                    warn(f"the token does not have {p} (needed to list your Pages)")
        try:
            info = fb_debug_token(client, cfg)
        except ApiError as exc:
            info = None
            warn(f"could not debug the token ({exc}); check FB_APP_ID / FB_APP_SECRET")
        if info:
            result["token"] = info
            when = "never expires" if info["never_expires"] else f"expires {info['expires_at']}"
            log(f"token: {info['type']} token, valid={info['is_valid']}, {when}")
            if not info["is_valid"]:
                problems.append("Meta says the token is not valid any more; generate a new one")
            days = token_days_left(info["expires_at"])
            if days is not None and days < TOKEN_WARN_DAYS:
                warn(f"the token expires in {days:.0f} days; run --refresh-token soon")
        if not ig_user_id:
            log("IG_USER_ID is not set: listing your Pages and their Instagram accounts (GET /me/accounts)")
            pages = fb_list_pages(client)
            result["pages"] = pages
            for p in pages:
                log(f"  Page {p['page_name']!r} (Page id {p['page_id']}): "
                    + (f"Instagram @{p['ig_username']} -> IG_USER_ID={p['ig_user_id']}" if p["ig_user_id"]
                       else "no Instagram professional account connected"))
            linked = [p for p in pages if p["ig_user_id"]]
            if opts.expect_username:
                linked = [p for p in linked if str(p["ig_username"]).lower() == opts.expect_username.lower()]
            if len(linked) == 1:
                ig_user_id = str(linked[0]["ig_user_id"])
                problems.append(f"IG_USER_ID is not set: add IG_USER_ID={ig_user_id} to {cfg.env_file}")
            else:
                problems.append("IG_USER_ID is not set and no single matching Instagram account was found "
                                + ("among your Pages" if pages else "(the token sees no Pages: is the Instagram "
                                   "account connected to a Facebook Page you manage, and was pages_show_list ticked?)"))
    if cfg.login == LOGIN_INSTAGRAM or ig_user_id:
        log("checking the account" + (f" (GET /{ig_user_id})" if cfg.login == LOGIN_FACEBOOK else " (GET /me)"))
        if cfg.login == LOGIN_FACEBOOK:
            me = get_ig_user(client, str(ig_user_id))
            check_identity(me, opts.expect_username, None)
            result.update(username=me.get("username"), ig_user_id=str(ig_user_id))
            log(f"account OK: @{me.get('username')} (IG_USER_ID {ig_user_id})"
                + (", matches --expect-username" if opts.expect_username else ""))
        else:
            me = get_me(client)
            ig_user_id = _identity_ok(me, cfg, opts, result)
            if not cfg.user_id:
                problems.append(f"IG_USER_ID is not set; add IG_USER_ID={me.get('user_id')} to {cfg.env_file}")
        log("checking the publishing limit")
        _check_limit(client, str(ig_user_id), result, strict=True)
    if not opts.expect_username:
        warn("no --expect-username given, so the username was only reported, not checked")
    log("verify-only: no write calls were made")
    if problems:
        for p in problems:
            log(f"TO FIX: {p}")
        raise IgPublishError("verification found problems: " + " | ".join(problems))
    result["ok"] = True
    log("verify-only: everything checked OK")
    return EXIT_OK


def _run_refresh(client: GraphClient, cfg: Config, opts: PublishOptions, args: argparse.Namespace,
                 result: Dict[str, Any]) -> int:
    log(f"refreshing the {cfg.login} access token " + ("(ig_refresh_token)" if cfg.login == LOGIN_INSTAGRAM
                                                         else "(fb_exchange_token)"))
    new = refresh_token(client, cfg)
    expires_at = ""
    if new["expires_in"]:
        expires_at = (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(seconds=new["expires_in"])
                      ).isoformat(timespec="seconds")
    backup = update_env_file(cfg.env_file, {"IG_ACCESS_TOKEN": new["access_token"], "IG_TOKEN_EXPIRES_AT": expires_at})
    result.update(token_refreshed=True, token_expires_at=expires_at or None, env_file=str(cfg.env_file))
    log(f"saved the new token ({mask_token(new['access_token'])}) to {cfg.env_file}"
        + (f"; previous file kept as {backup}" if backup else "")
        + (f"; it expires {expires_at}" if expires_at else "; Meta gave no expiry"))
    if "environment variable" in cfg.sources.get("IG_ACCESS_TOKEN", ""):
        result["warnings"].append("IG_ACCESS_TOKEN is also set as an environment variable, which overrides the "
                                  "file: update or remove it")
        log(f"WARNING: {result['warnings'][-1]}")
    # Check that the new token works (read-only).
    check = GraphClient(new["access_token"], cfg.api_version, max_retries=args.max_retries, host=cfg.host)
    try:
        if cfg.login == LOGIN_FACEBOOK and not cfg.user_id:
            me = check.get("me", {"fields": "id,name"}, what="new token check (GET /me)")
            log(f"new token works (Facebook user/Page {me.get('name')!r})")
        else:
            me = get_ig_user(check, str(cfg.user_id)) if cfg.login == LOGIN_FACEBOOK else get_me(check)
            check_identity(me, opts.expect_username, cfg.user_id)
            result["username"] = me.get("username")
            log(f"new token works for @{me.get('username')}")
    except IgPublishError as exc:
        raise IgPublishError(f"the new token was saved, but checking it failed: {exc}. The previous env file is at "
                             f"{backup}") from exc
    finally:
        check.close()
    result["ok"] = True
    return EXIT_OK


def _run_online(client: GraphClient, cfg: Config, opts: PublishOptions, video: Optional[VideoInfo],
                args: argparse.Namespace, result: Dict[str, Any]) -> int:
    warnings, issues = result["warnings"], result["issues"]
    total = 7 + (0 if opts.video_url else 1)
    n = iter(range(1, 20))

    log(f"[{next(n)}/{total}] checking the account "
        + (f"(GET /{cfg.user_id})" if cfg.login == LOGIN_FACEBOOK else "(GET /me)"))
    ig_user_id = _identity_ok(get_identity(client, cfg), cfg, opts, result)

    log(f"[{next(n)}/{total}] checking the publishing limit")
    _check_limit(client, ig_user_id, result, strict=False)

    params = build_container_params(opts, cfg.login)
    log(f"[{next(n)}/{total}] creating the Reels container: "
        + ", ".join(f"{k}={v if k != 'caption' else repr(v[:60] + ('...' if len(v) > 60 else ''))}"
                    for k, v in params.items()))
    container = create_container(client, ig_user_id, params, cfg.login)
    container_id = str(container["id"])
    result["container_id"] = container_id
    log(f"container {container_id} created")

    if not opts.video_url:
        assert video is not None
        log(f"[{next(n)}/{total}] uploading {video.size_bytes:,} bytes")
        upload_video(client, container, video, warnings)
        log("upload accepted")

    log(f"[{next(n)}/{total}] waiting for Instagram to process the video (timeout {args.poll_timeout:g}s)")
    wait_for_container(client, container_id, timeout=args.poll_timeout, interval=args.poll_interval)

    log(f"[{next(n)}/{total}] publishing")
    result["retry_safe"] = False  # from here on a blind retry could post twice
    try:
        pub = publish_container(client, ig_user_id, container_id, poll_timeout=args.poll_timeout,
                                poll_interval=args.poll_interval)
    except PublishUnknownError:
        raise
    except IgPublishError:
        result["retry_safe"] = True  # a definite rejection: nothing went live
        raise
    media_id = str(pub["id"])
    result.update(published=True, media_id=media_id)
    log(f"PUBLISHED: media {media_id}")
    if pub.get("_recovered"):
        warnings.append("the publish response was lost; the media id was recovered from the account's recent media")
    if pub.get("permalink"):
        result["permalink"] = pub["permalink"]
    if pub.get("config_issue"):
        issues.append(f"Instagram published the reel but reported config_issue={pub['config_issue']} "
                      "(e.g. CAPTION_NOT_ATTACHED); fix it in the app")

    log(f"[{next(n)}/{total}] reading back the permalink")
    try:
        media = client.get(media_id, {"fields": MEDIA_FIELDS[cfg.login]}, what="permalink read-back")
        result.update(permalink=media.get("permalink") or result["permalink"], shortcode=media.get("shortcode"),
                      published_at=media.get("timestamp"))
    except ApiError as exc:
        log(f"WARNING: {exc}")
    if not result["permalink"]:
        issues.append(f"published (media {media_id}) but the permalink could not be read back")

    if opts.collaborators:
        log(f"[{next(n)}/{total}] checking the collaborator invite(s)")
        status, invites, problem = verify_collaborators(client, media_id, opts.collaborators)
        result.update(collaborators_status=status, collaborator_invites=invites)
        if problem:
            issues.append(problem)
        else:
            log("collaborators: " + ", ".join(f"@{k} ({v or 'invited'})" for k, v in invites.items()))
    else:
        log(f"[{next(n)}/{total}] no collaborators requested")

    for issue in issues:
        log(f"NEEDS A MANUAL CHECK: {issue}")
    log(f"done: {result['permalink'] or media_id}")
    if issues:
        result["ok"] = False
        result["error"] = "published, but: " + " | ".join(issues)
        return EXIT_PUBLISHED_WITH_ISSUES
    result["ok"] = True
    return EXIT_OK


def main(argv: Optional[List[str]] = None) -> int:
    _setup_streams()
    REDACT.reset()
    argv = list(sys.argv[1:] if argv is None else argv)
    result = _new_result()
    result_path = _prescan_result_json(argv)
    try:
        args = build_parser().parse_args(argv)
        result_path = args.result_json
        code = run(args, result)
    except IgPublishError as exc:
        code = exc.exit_code
        result["error"] = REDACT(str(exc))
        log(f"ERROR: {exc}")
    except KeyboardInterrupt:
        code = EXIT_FAILED if result["retry_safe"] else EXIT_UNKNOWN
        result["error"] = "interrupted" + ("" if result["retry_safe"] else " during publishing: check the account")
        log(f"ERROR: {result['error']}")
    except Exception as exc:  # a bug: still report it, redacted
        code = EXIT_UNKNOWN if not result["retry_safe"] and not result["published"] else EXIT_FAILED
        result["error"] = REDACT(f"unexpected {type(exc).__name__}: {exc}")
        log("ERROR: " + traceback.format_exc())
    if result["published"] and code not in (EXIT_OK, EXIT_PUBLISHED_WITH_ISSUES):
        code = EXIT_PUBLISHED_WITH_ISSUES  # it is live: never let a later failure look like "nothing posted"
        result["issues"].append(f"published, then failed: {result['error']}")
    if result["published"]:
        result["retry_safe"] = False
    result["timestamp"] = _now_iso()
    result["ok"] = result["ok"] and code == EXIT_OK
    result["exit_code"] = code
    if result_path and not _write_result_file(result, result_path):
        # The workflow reads that file, so not writing it fails the run (stdout still gets the JSON).
        code = EXIT_PUBLISHED_WITH_ISSUES if result["published"] else (code or EXIT_FAILED)
        result["issues" if result["published"] else "warnings"].append(f"could not write {result_path}")
        result.update(ok=False, exit_code=code)
    print(REDACT(json.dumps(result, indent=2, ensure_ascii=True)), flush=True)
    return code


if __name__ == "__main__":
    sys.exit(main())
