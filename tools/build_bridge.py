"""Masaüstü köprüsünü derler ve dist/PolyglotChatTranslator-windows-<sürüm>.zip olarak paketler.

Tek dosyalık exe (--onefile) yerine klasör olarak derlenir: tek dosyalık exe açılırken kendini geçici bir
klasöre çıkarır, antivirüslerin yapay zekâ tahminleri (Defender "Wacatac.B!ml" gibi) bunu zararlı
yazılıma benzetir. Klasör hâli, Windows sürüm bilgisi ve simge bu yanlış alarmları azaltır.
Zip'in içinde tek bir PolyglotChatTranslator klasörü vardır: PolyglotChatTranslator.exe ve _internal.
GitHub'daki derleme iş akışı ve Derle.bat bunu kullanır: python tools/build_bridge.py
(PyInstaller ve Pillow kurulu olmalı)
"""
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
BUILD = os.path.join(ROOT, "build")
APP = os.path.join(DIST, "PolyglotChatTranslator")
TOC = os.path.join(ROOT, "addon", "PolyglotChatTranslator", "PolyglotChatTranslator.toc")
ART = os.path.join(ROOT, "docs", "logo")

VERSION_INFO = """VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'Polyglot Chat Translator'),
      StringStruct('FileDescription', 'PolyglotChatTranslator desktop bridge'),
      StringStruct('FileVersion', '{text}'),
      StringStruct('InternalName', 'PolyglotChatTranslator'),
      StringStruct('LegalCopyright', 'MIT License, Polyglot Chat Translator contributors and PlusWorks Studio'),
      StringStruct('OriginalFilename', 'PolyglotChatTranslator.exe'),
      StringStruct('ProductName', 'PolyglotChatTranslator'),
      StringStruct('ProductVersion', '{text}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def version() -> str:
    """Sürüm numarası eklentinin .toc dosyasından gelir (tek yerde tutulur)."""
    with open(TOC, encoding="utf-8") as f:
        match = re.search(r"^## Version:\s*([\d.]+)", f.read(), re.M)
    return match.group(1) if match else "0.0.0"


# Fork: pictures and the heading font of the program's look, with the font's license (app/theme.py asset())
ASSETS = (os.path.join(ROOT, "app", "assets", "emblem.png"),
          os.path.join(ROOT, "addon", "PolyglotChatTranslator", "Fonts", "Alegreya.ttf"))


def assets() -> list[str]:
    """PyInstaller arguments for the files the program shows. PCT_TEST_BUILD=1 marks a build for trying out:
    the program then calls itself a test version (app/updates.py test_build())."""
    files = list(ASSETS)
    if os.environ.get("PCT_TEST_BUILD") == "1":
        mark = os.path.join(BUILD, "test-build.txt")
        with open(mark, "w", encoding="utf-8") as f:
            f.write("test build\n")
        files.append(mark)
    return [part for path in files for part in ("--add-data", path + os.pathsep + "assets")]


def copy_notices() -> None:
    # Fork: the built folder holds Python, Tcl/Tk and OpenSSL, so their license texts travel with it
    # (the setup takes the whole folder).
    shutil.copy(os.path.join(ROOT, "THIRD-PARTY-NOTICES.txt"), APP)
    folder = os.path.join(APP, "licenses")
    os.makedirs(folder, exist_ok=True)
    shutil.copy(os.path.join(ROOT, "addon", "PolyglotChatTranslator", "Fonts", "OFL.txt"),
                os.path.join(folder, "Alegreya-OFL.txt"))
    python_license = os.path.join(sys.base_prefix, "LICENSE.txt")
    if os.path.isfile(python_license):
        shutil.copy(python_license, os.path.join(folder, "Python-LICENSE.txt"))
    else:
        print("warning: no LICENSE.txt in", sys.base_prefix, "- Python license text not copied")


def main() -> int:
    text = version()
    nums = tuple((list(map(int, text.split("."))) + [0, 0, 0, 0])[:4])
    os.makedirs(BUILD, exist_ok=True)
    version_file = os.path.join(BUILD, "version.txt")
    with open(version_file, "w", encoding="utf-8") as f:
        f.write(VERSION_INFO.format(nums=nums, text=text))
    icon = os.path.join(BUILD, "PolyglotChatTranslator.ico")
    # Fork: the emblem instead of the whole logo, whose words cannot be read in an icon; each size drawn for itself
    sys.path.insert(0, ART)
    import make_emblem
    sizes = (256, 64, 48, 32, 24, 16)
    first, *rest = [make_emblem.emblem(size) for size in sizes]
    first.save(icon, sizes=[(size, size) for size in sizes], append_images=rest)

    shutil.rmtree(APP, ignore_errors=True)
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed",
        "--name", "PolyglotChatTranslator", "--paths", os.path.join(ROOT, "app"),
        "--version-file", version_file, "--icon", icon,
        "--distpath", DIST, "--workpath", BUILD, "--specpath", BUILD,
        # Fork: Claude's SDK loads parts of itself late, and two of its packages read their own version
        # (and OpenTelemetry its entry points) from the package metadata when imported.
        "--collect-submodules", "anthropic",
        "--copy-metadata", "httpx2", "--copy-metadata", "httpcore2", "--copy-metadata", "opentelemetry-api",
        *assets(),
        os.path.join(ROOT, "app", "main.pyw"),
    ], check=True)

    copy_notices()
    for old in os.listdir(DIST):                       # önceki sürümlerin zip'i karışmasın
        if old.startswith("PolyglotChatTranslator-windows") and old.endswith(".zip"):
            os.remove(os.path.join(DIST, old))
    target = os.path.join(DIST, f"PolyglotChatTranslator-windows-{text}.zip")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for folder, _dirs, files in os.walk(APP):
            for name in sorted(files):
                path = os.path.join(folder, name)
                archive.write(path, os.path.relpath(path, DIST).replace(os.sep, "/"))
        archive.write(os.path.join(ROOT, "LICENSE"), "PolyglotChatTranslator/LICENSE")
    print("->", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
