"""Yeni sürüm denetimi: GitHub'daki son sürümün numarasını sorar, daha yeniyse köprü haber verir.
GitHub'a giden istekler sürümü sormak ve dosyasını indirmektir; ayar, dil ya da metin gönderilmez.

Fork: after a click the program downloads the new setup (or the addon zip) itself. Only files of this
project's own release page are accepted, and only when their SHA-256 matches the one GitHub states."""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from ctypes import wintypes

REPO = "Eifellayer/PolyglotChatTranslator"              # fork: yeni sürümler çatalın kendi sayfasından
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_URL = f"https://github.com/{REPO}/releases/latest"
ISSUES_URL = f"https://github.com/{REPO}/issues/new"       # fork: bug reports and suggestions
TIMEOUT = 10
CHECK_EVERY_SECONDS = 3 * 60 * 60                    # a running program asks again every three hours

TOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "addon", "PolyglotChatTranslator", "PolyglotChatTranslator.toc")


class _FixedFileInfo(ctypes.Structure):
    _fields_ = [(name, wintypes.DWORD) for name in (
        "dwSignature", "dwStrucVersion", "dwFileVersionMS", "dwFileVersionLS", "dwProductVersionMS",
        "dwProductVersionLS", "dwFileFlagsMask", "dwFileFlags", "dwFileOS", "dwFileType", "dwFileSubtype",
        "dwFileDateMS", "dwFileDateLS")]


def _exe_version(path: str) -> str:
    """Derlenmiş exe'nin Windows sürüm bilgisinden "1.6.2" gibi sürüm numarası (build_bridge.py yazar)."""
    try:
        version = ctypes.WinDLL("version")
    except OSError:
        return ""
    version.GetFileVersionInfoSizeW.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p]
    version.GetFileVersionInfoW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    version.VerQueryValueW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_void_p),
                                       ctypes.POINTER(wintypes.UINT)]
    size = version.GetFileVersionInfoSizeW(path, None)
    if not size:
        return ""
    buffer = ctypes.create_string_buffer(size)
    if not version.GetFileVersionInfoW(path, 0, size, buffer):
        return ""
    pointer, length = ctypes.c_void_p(), wintypes.UINT()
    if not version.VerQueryValueW(buffer, "\\", ctypes.byref(pointer), ctypes.byref(length)) or not pointer.value:
        return ""
    info = ctypes.cast(pointer, ctypes.POINTER(_FixedFileInfo)).contents
    nums = [info.dwFileVersionMS >> 16, info.dwFileVersionMS & 0xFFFF,
            info.dwFileVersionLS >> 16, info.dwFileVersionLS & 0xFFFF]
    if nums[3] == 0:
        nums = nums[:3]
    return ".".join(map(str, nums))


def _toc_version() -> str:
    """Kaynak koddan çalışırken sürüm, eklentinin .toc dosyasından okunur (tek yerde tutulur)."""
    try:
        with open(TOC, encoding="utf-8") as f:
            match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    except OSError:
        return ""
    return match.group(1) if match else ""


def current_version() -> str:
    if getattr(sys, "frozen", False):
        return _exe_version(sys.executable)
    return _toc_version()


def test_build() -> bool:
    """Fork: True for a program built for trying out (tools/build_bridge.py puts the mark next to it)."""
    return bool(getattr(sys, "frozen", False)) and os.path.exists(
        os.path.join(getattr(sys, "_MEIPASS", ""), "assets", "test-build.txt"))


def version_text(version: str) -> str:
    """The version as the program shows it: "1.0.57", with "test" behind it in a test build."""
    return (version + " (Test)").strip() if test_build() else version


def report_url(kind: str, version: str = "") -> str:
    """Address of the report form: kind "bug" or "idea". The version is filled in, nothing else is sent."""
    if kind == "idea":
        return f"{ISSUES_URL}?template=vorschlag.yml"
    query = {"template": "fehler.yml", "where": "Windows-Programm / Windows program"}
    if version:
        query["version"] = version
    return f"{ISSUES_URL}?{urllib.parse.urlencode(query)}"


def parse(text: str) -> tuple[int, ...]:
    """"v1.6.10" -> (1, 6, 10). Sayı olmayan kısımlar (ön ek, -beta gibi) atılır."""
    match = re.search(r"\d+(?:\.\d+)*", text or "")
    if not match:
        return ()
    nums = [int(part) for part in match.group(0).split(".")]
    while len(nums) > 1 and nums[-1] == 0:               # 1.6.0 ile 1.6 aynıdır
        nums.pop()
    return tuple(nums)


def is_newer(latest: str, current: str) -> bool:
    new, old = parse(latest), parse(current)
    return bool(new) and bool(old) and new > old


def latest_version() -> str:
    """GitHub'daki son sürümün etiketi ("v1.6.3"). Ağ ya da GitHub hatasında OSError/ValueError yükselir."""
    request = urllib.request.Request(API_URL, headers={
        "User-Agent": "PolyglotChatTranslator-bridge", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        data = json.loads(response.read().decode("utf-8"))
    tag = data.get("tag_name") or ""
    if not parse(tag):
        raise ValueError("sürüm etiketi okunamadı")
    return tag.lstrip("vV")


# ---- fork: download and install ---------------------------------------------------------------
DOWNLOAD_PREFIX = f"https://github.com/{REPO}/releases/download/"
SETUP_ARGS = "/SILENT /SUPPRESSMSGBOXES /NORESTART /RELAUNCH=1"     # the setup closes and restarts the program


def release_from(data: dict) -> dict:
    """The parts of GitHub's release answer that are used: version and, per file, address, size, SHA-256."""
    version = (data.get("tag_name") or "").lstrip("vV")
    if not parse(version):
        raise ValueError("no version in the release")
    assets = {}
    for item in data.get("assets") or []:
        digest = item.get("digest") or ""
        assets[item.get("name") or ""] = {
            "name": item.get("name") or "", "url": item.get("browser_download_url") or "",
            "size": int(item.get("size") or 0), "sha256": digest[7:].lower() if digest.startswith("sha256:") else ""}
    return {"version": version, "assets": assets}


def latest_release() -> dict:
    request = urllib.request.Request(API_URL, headers={
        "User-Agent": "PolyglotChatTranslator-bridge", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return release_from(json.loads(response.read().decode("utf-8")))


def pick(release: dict, kind: str) -> dict:
    """The release's setup ("setup", .exe) or addon ("addon", .zip) file. ValueError when it cannot be trusted."""
    ending = ".exe" if kind == "setup" else ".zip"
    for name, asset in release["assets"].items():
        if name == f"PolyglotChatTranslator-{kind}-{release['version']}{ending}":
            if not asset["url"].startswith(DOWNLOAD_PREFIX) or len(asset["sha256"]) != 64 or asset["size"] <= 0:
                raise ValueError("the release file has no usable address or checksum")
            return asset
    raise ValueError("the release has no such file")


def download(asset: dict, folder: str, progress=None, opener=urllib.request.urlopen) -> str:
    """Downloads into folder and returns the path. The file only gets its name once size and SHA-256 match."""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, os.path.basename(asset["name"]))
    part, sha, got = path + ".part", hashlib.sha256(), 0
    request = urllib.request.Request(asset["url"], headers={"User-Agent": "PolyglotChatTranslator-bridge"})
    with opener(request, timeout=60) as response, open(part, "wb") as out:
        while True:
            block = response.read(1 << 16)
            if not block:
                break
            out.write(block)
            sha.update(block)
            got += len(block)
            if progress:
                progress(min(100, got * 100 // asset["size"]))
    if got != asset["size"] or sha.hexdigest() != asset["sha256"]:
        os.remove(part)
        raise ValueError("the downloaded file does not match its checksum")
    os.replace(part, path)
    return path


def installed_by_setup() -> bool:
    """True for a copy installed by the setup; a copy unpacked from the zip is updated by hand."""
    return bool(getattr(sys, "frozen", False)) and os.path.exists(
        os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "unins000.exe"))


def run_setup(path: str) -> None:
    """Starts the downloaded setup. Windows asks for permission itself; the setup closes this program."""
    result = ctypes.windll.shell32.ShellExecuteW(None, "open", path, SETUP_ARGS, None, 1)
    if result <= 32:
        raise OSError(f"the setup could not be started ({result})")
