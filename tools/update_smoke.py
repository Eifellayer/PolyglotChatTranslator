"""Fork: checks on the build machine (Windows) what the program does for an update with one click.

1. The addon zip of this build is downloaded through app/updates.py from a local web server, checked
   against its SHA-256 and installed by app/addoninstall.py into a made-up game folder; a file with a
   wrong checksum is refused.
2. The setup of this build is started the way the program starts it (silent, /RELAUNCH=1) into a
   temporary folder: it has to install the program and start it again by itself.
"""
import functools
import glob
import hashlib
import http.server
import os
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))
import addoninstall  # noqa: E402
import updates  # noqa: E402

DIST = os.path.join(ROOT, "dist")
EXE = "PolyglotChatTranslator.exe"


def asset(path: str, port: int) -> dict:
    with open(path, "rb") as f:
        data = f.read()
    return {"name": os.path.basename(path), "url": f"http://127.0.0.1:{port}/{os.path.basename(path)}",
            "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def running() -> bool:
    # CSV output: the table cuts image names at 25 characters, one short of this program's name
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH", "/FI", f"IMAGENAME eq {EXE}"],
                         capture_output=True, text=True).stdout
    return EXE.lower() in out.lower()


def main() -> int:
    version = updates.current_version()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=DIST)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    work = tempfile.mkdtemp(prefix="pct-update-")

    # 1. addon
    zip_asset = asset(os.path.join(DIST, f"PolyglotChatTranslator-addon-{version}.zip"), port)
    release = updates.release_from({"tag_name": "v" + version, "assets": [
        {"name": zip_asset["name"], "size": zip_asset["size"], "digest": "sha256:" + zip_asset["sha256"],
         "browser_download_url": updates.DOWNLOAD_PREFIX + f"v{version}/" + zip_asset["name"]}]})
    assert updates.pick(release, "addon")["sha256"] == zip_asset["sha256"]
    path = updates.download(zip_asset, os.path.join(work, "dl"))
    game = os.path.join(work, "World of Warcraft", "_forever_")
    os.makedirs(game)
    assert addoninstall.game_folders([os.path.join(game, "Wow.exe")], drives=[]) == [game]
    assert addoninstall.installed_version(game) == ""
    count = addoninstall.install(path, game)
    assert addoninstall.installed_version(game) == version, addoninstall.installed_version(game)
    print(f"addon {version}: downloaded, checked, {count} files installed")
    try:
        updates.download({**zip_asset, "sha256": "0" * 64}, os.path.join(work, "bad"))
        raise AssertionError("a file with a wrong checksum was accepted")
    except ValueError:
        print("wrong checksum: refused")
    server.shutdown()

    # 2. setup, started as the program starts it
    setups = glob.glob(os.path.join(DIST, f"PolyglotChatTranslator-setup-{version}.exe"))
    assert len(setups) == 1, setups
    assert not running(), "the program must not run before the check"
    target = os.path.join(work, "program")
    started = time.monotonic()
    log = os.path.join(work, "setup.log")
    subprocess.run([setups[0], *updates.SETUP_ARGS.split(), "/DIR=" + target, "/LOG=" + log], check=True, timeout=600)
    assert os.path.exists(os.path.join(target, EXE)), "the setup installed nothing"
    deadline = time.monotonic() + 60
    while not running() and time.monotonic() < deadline:
        time.sleep(1)
    if not running():                                    # say why before failing
        with open(log, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
        print("\n".join(line for line in lines if EXE in line or "Run entry" in line or "Exception" in line or "relaunch" in line.lower()))
        program = subprocess.Popen([os.path.join(target, EXE)])
        time.sleep(15)
        print("started by hand: exit code", program.poll(), "running", running())
        for name in ("bridge.log", "error.log"):
            path = os.path.join(os.environ.get("APPDATA", ""), "PolyglotChatTranslator", name)
            if os.path.exists(path):
                print("==", name)
                print(open(path, encoding="utf-8", errors="replace").read()[-1500:])
        subprocess.run(["taskkill", "/F", "/IM", EXE], capture_output=True)
    assert running(), "the setup did not start the program again"
    print(f"setup {version}: installed silently and the program started again ({time.monotonic() - started:.0f} s)")
    subprocess.run(["taskkill", "/F", "/IM", EXE], capture_output=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
