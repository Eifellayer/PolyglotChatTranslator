"""Fork: installs the game addon from the program, for players who did not get it from CurseForge.

Finds the game's folders, reads which addon version is in them and unpacks the addon zip of a release
into Interface\\AddOns. Nothing outside the addon's own folder is written."""
from __future__ import annotations

import os
import re
import shutil
import string
import zipfile

ADDON = "PolyglotChatTranslator"
FLAVORS = ("_forever_", "_classic_era_", "_retail_")      # the game versions the addon supports
_COMMON = ("Program Files (x86)\\World of Warcraft", "Program Files\\World of Warcraft", "World of Warcraft",
           "Games\\World of Warcraft", "Spiele\\World of Warcraft", "Battle.net\\World of Warcraft")


def _registry_roots() -> list[str]:
    roots = []
    try:
        import winreg
        for view in (winreg.KEY_WOW64_32KEY, winreg.KEY_WOW64_64KEY):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Blizzard Entertainment\World of Warcraft",
                                    0, winreg.KEY_READ | view) as key:
                    roots.append(str(winreg.QueryValueEx(key, "InstallPath")[0]))
            except OSError:
                pass
    except Exception:                                    # no registry (tests, other systems)
        pass
    return roots


def flavor_of(path: str) -> str:
    """The game-version folder (…\\World of Warcraft\\_forever_) a path lies in or names, else ""."""
    parts = os.path.normpath(path or "").split(os.sep)
    for index, part in enumerate(parts):
        if part.lower() in FLAVORS:
            return os.sep.join(parts[:index + 1])
    return ""


def game_folders(extra=(), drives=None) -> list[str]:
    """Existing game-version folders: from the given paths (running game, remembered folder), the
    registry and the usual places on every drive."""
    if drives is None:
        drives = [f"{letter}:\\" for letter in string.ascii_uppercase if os.path.exists(f"{letter}:\\")]
    roots = []
    for path in list(extra) + _registry_roots():
        if path:
            flavor = flavor_of(path)
            roots.append(os.path.dirname(flavor) if flavor else os.path.normpath(path))
    roots += [os.path.join(drive, common) for drive in drives for common in _COMMON]
    found = []
    for root in roots:
        for flavor in FLAVORS:
            folder = os.path.join(root, flavor)
            if os.path.isdir(folder) and folder.lower() not in [f.lower() for f in found]:
                found.append(folder)
    return found


def addon_folder(flavor_dir: str) -> str:
    return os.path.join(flavor_dir, "Interface", "AddOns", ADDON)


def installed_version(flavor_dir: str) -> str:
    """The addon's version in that game folder, "" when it is not installed."""
    try:
        with open(os.path.join(addon_folder(flavor_dir), ADDON + ".toc"), encoding="utf-8", errors="replace") as f:
            match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    except OSError:
        return ""
    return match.group(1) if match else ""


def install(zip_path: str, flavor_dir: str) -> int:
    """Unpacks the addon into the game folder and returns the number of files. Only entries inside the
    addon's own folder are accepted; the old copy is replaced once the new one is complete."""
    addons = os.path.join(flavor_dir, "Interface", "AddOns")
    os.makedirs(addons, exist_ok=True)
    staging = os.path.join(addons, ADDON + ".new")
    shutil.rmtree(staging, ignore_errors=True)
    try:
        count = _unpack(zip_path, staging)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    final = addon_folder(flavor_dir)
    # Copy over the old folder instead of deleting it first: a font the game holds open stays usable.
    shutil.copytree(staging, final, dirs_exist_ok=True)
    shutil.rmtree(staging, ignore_errors=True)
    return count


def _unpack(zip_path: str, staging: str) -> int:
    count = 0
    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            name = info.filename.replace("\\", "/")
            if info.is_dir():
                continue
            parts = name.split("/")
            if parts[0] != ADDON or len(parts) < 2 or any(p in ("", ".", "..") or ":" in p for p in parts):
                raise ValueError("the addon file contains something that does not belong to the addon")
            target = os.path.join(staging, *parts[1:])
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with archive.open(info) as source, open(target, "wb") as out:
                shutil.copyfileobj(source, out)
            count += 1
    if not os.path.exists(os.path.join(staging, ADDON + ".toc")):
        raise ValueError("the addon file is incomplete")
    return count
