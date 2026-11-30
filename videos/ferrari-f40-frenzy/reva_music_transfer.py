"""Receive the supplied soundtrack without placing it in the public repository."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

RECEIPT = ".github/reva-music-receipt.json"
PUBLIC = ".github/reva-music.pub"


def github(*args):
    return subprocess.check_output(["gh", "api", *args])


def openssl(*args, data=None):
    return subprocess.check_output(["openssl", *args], input=data)


def receive():
    os.umask(0o077)
    work = Path(os.environ["RUNNER_TEMP"])/"reva-music"
    work.mkdir(exist_ok=True)
    private = work/"private.pem"
    public = work/"public.pem"
    openssl("genpkey", "-quiet", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072",
            "-out", str(private))
    openssl("pkey", "-in", str(private), "-pubout", "-out", str(public))
    digest = hashlib.sha256(public.read_bytes()).hexdigest()
    repository = "repos/"+os.environ["GITHUB_REPOSITORY"]
    branch = os.environ["TRANSFER_BRANCH"]
    github("-X", "POST", f"{repository}/git/refs", "-f", f"ref=refs/heads/{branch}",
           "-f", "sha="+os.environ["GITHUB_SHA"])
    github("-X", "PUT", f"{repository}/contents/{PUBLIC}", "-f", f"branch={branch}",
           "-f", "message=Advertise the one-use Rev A music transfer key",
           "-f", "content="+base64.b64encode(public.read_bytes()).decode())
    for _ in range(120):
        response = subprocess.run(["gh", "api", f"{repository}/contents/{RECEIPT}?ref={branch}",
                                   "--jq", ".content"], capture_output=True)
        if response.returncode == 0:
            receipt = json.loads(base64.b64decode(response.stdout))
            if receipt["key_id"] == digest:
                break
        elif b"404" not in response.stderr:
            raise RuntimeError("Unable to read the music transfer receipt.")
        time.sleep(10)
    else:
        raise RuntimeError("Timed out waiting for the supplied track.")

    blob = receipt["blob"]
    if not re.fullmatch(r"[a-f0-9]{40}", blob):
        raise ValueError("Invalid encrypted music blob reference.")
    encrypted = base64.b64decode(github(f"{repository}/git/blobs/{blob}", "--jq", ".content"))
    key = openssl("pkeyutl", "-decrypt", "-inkey", str(private), "-pkeyopt",
                  "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha256",
                  data=base64.b64decode(receipt["wrapped"]))
    private.unlink()
    if len(key) != 48:
        raise ValueError("Unexpected transfer key length.")
    track = openssl("enc", "-d", "-aes-256-ctr", "-K", key[:32].hex(), "-iv",
                    key[32:].hex(), data=encrypted)
    if hashlib.sha256(track).hexdigest() != receipt["sha256"]:
        raise ValueError("The supplied track failed SHA-256 verification.")
    output = Path("out/music/music.mp3")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(track)


if __name__ == "__main__":
    receive()
