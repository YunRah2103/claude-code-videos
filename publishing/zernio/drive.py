"""Download a private Google Drive MP4 using a read-only service account."""

import base64
import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from urllib.parse import urlencode

from .manifest import WorkflowError, require

TOKEN_URL = "https://oauth2.googleapis.com/token"
DRIVE_URL = "https://www.googleapis.com/drive/v3/files/"
SCOPE = "https://www.googleapis.com/auth/drive.readonly"


def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=")


def access_token(client, credentials):
    now = int(datetime.now(UTC).timestamp())
    claims = {"iss": credentials["client_email"], "scope": SCOPE, "aud": TOKEN_URL,
              "iat": now, "exp": now + 300}
    message = b".".join(encode(json.dumps(part).encode()) for part in (
        {"alg": "RS256", "typ": "JWT"}, claims,
    ))
    # The service account private key stays in memory and is passed on a pipe.
    read_fd, write_fd = os.pipe()
    with os.fdopen(read_fd, "rb") as key, os.fdopen(write_fd, "wb", buffering=0) as pipe:
        private_key = credentials["private_key"].encode()
        require(len(private_key) < 4096, "Invalid Google Drive service account key.")
        pipe.write(private_key)
        pipe.close()
        signed = subprocess.run(["openssl", "dgst", "-sha256", "-sign", f"/dev/fd/{key.fileno()}"],
                                pass_fds=(key.fileno(),), input=message,
                                capture_output=True, timeout=10)
    require(signed.returncode == 0, "Could not sign the Google Drive token request.")
    assertion = b".".join((message, encode(signed.stdout))).decode()
    request = urllib.request.Request(TOKEN_URL, data=urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion,
    }).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    with client.open(request, timeout=30) as response:
        return json.load(response)["access_token"]


def open_video(client, file_id):
    require(isinstance(file_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,200}", file_id),
            "The Drive source must identify the exact Drive file ID.")
    secret = os.getenv("GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON")
    require(secret, "GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON is required for private Drive videos.")
    try:
        token = access_token(client, json.loads(secret))
        request = urllib.request.Request(
            DRIVE_URL + file_id + "?alt=media&supportsAllDrives=true",
            headers={"Authorization": f"Bearer {token}"},
        )
        return client.open(request, timeout=90)
    except urllib.error.HTTPError as error:
        error.close()
        raise WorkflowError(f"Google Drive returned HTTP {error.code}. Check access to the approved file.") from None
    except (ValueError, KeyError, OSError, subprocess.TimeoutExpired):
        raise WorkflowError("Google Drive could not authenticate or download the approved file.") from None
