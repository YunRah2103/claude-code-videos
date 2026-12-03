"""Fetch and verify the pinned free LFA via Blendkit's download endpoint."""
from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import urlopen
from uuid import uuid4

DOWNLOAD = "https://www.blendkit.com/api/v1/downloads/58bf4f6b-8b21-4d04-a061-f1531e8f8ce3/"
CHECKSUM = Path(__file__).with_name("BLENDKIT-SOURCE.sha256").read_text().split()[0]


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def fetch(destination):
    if destination.is_file() and digest(destination) == CHECKSUM:
        return
    params = urlencode({"scene_uuid": str(uuid4())})
    with urlopen(f"{DOWNLOAD}?{params}", timeout=30) as response:
        file_url = json.load(response)["filePath"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        download = subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location",
                                   "--max-time", "120", "--output", str(temporary), file_url])
        if download.returncode:
            raise RuntimeError("Blendkit download failed; retry or fetch the native file through the add-on")
        if digest(temporary) != CHECKSUM:
            raise ValueError("Blendkit returned a different source revision")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    fetch(args.destination)
    print(f"Verified {args.destination}")


if __name__ == "__main__":
    main()
