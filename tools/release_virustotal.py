"""Write the VirusTotal report links of the built files into a GitHub release.

Used by the build after the files have been sent to VirusTotal. A report is
addressed by the SHA-256 of the file, so the links need nothing from the upload
step. The section is rewritten on every run: a rebuild replaces the files of a
release, and links to the old files would point to reports of files that are gone.

Usage: python tools/release_virustotal.py <tag> <owner/repo> <glob> [<glob> ...]
"""
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HEADING = "### Virenprüfung (VirusTotal)"
INTRO = "Ergebnis für genau diese Dateien, geprüft von rund 70 Virenscannern:"
REPORT = "https://www.virustotal.com/gui/file/"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def with_links(body, files):
    """Return the release text with our section replaced by links to `files`.

    `files` is a list of (name, sha256). Without files the text loses the section.
    """
    body = (body or "").replace("\r\n", "\n").split(HEADING)[0].rstrip()
    if not files:
        return body
    lines = ["- [%s](%s%s)" % (name, REPORT, digest) for name, digest in files]
    section = "\n".join([HEADING, "", INTRO, ""] + lines)
    return (body + "\n\n" + section) if body else section


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    tag, repo, patterns = argv[1], argv[2], argv[3:]
    files = []
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            files.append((os.path.basename(path), sha256(path)))
    if not files:
        print("No files matched, release left as it is.")
        return 0
    shown = subprocess.run(["gh", "release", "view", tag, "--repo", repo, "--json", "body"],
                           check=True, capture_output=True)
    body = json.loads(shown.stdout.decode("utf-8")).get("body") or ""
    # A file keeps the umlauts intact; the Windows console would not.
    handle, path = tempfile.mkstemp(suffix=".md")
    with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as out:
        out.write(with_links(body, files))
    try:
        subprocess.run(["gh", "release", "edit", tag, "--repo", repo, "--notes-file", path], check=True)
    finally:
        os.remove(path)
    for name, digest in files:
        print("%s -> %s%s" % (name, REPORT, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
