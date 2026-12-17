"""Fork: built-in local AI, no internet and no graphics memory needed.

One click in the settings downloads two things once into %LOCALAPPDATA%\\PolyglotChatTranslator\\local-ai:
- llama.cpp (MIT), the CPU-only Windows build, from GitHub;
- a Gemma 3 model (Google's Gemma Terms of Use), 4-bit, 12B (about 7.3 GB) or 4B (about 2.5 GB), from Hugging Face.
After that the program starts llama.cpp in the background (CPU only, few threads, below normal priority so
the game stays smooth) and talks to it like any OpenAI compatible service on 127.0.0.1.
Uses about 8 GB (12B) or 3 GB (4B) of RAM while the program runs.

The exe is stored as tf-llama-server.exe so the installer can stop exactly this process without
touching any other llama.cpp on the computer.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
import urllib.request
import zipfile

LLAMA_TAG = "b12939"
LLAMA_ZIP = f"llama-{LLAMA_TAG}-bin-win-cpu-x64.zip"
LLAMA_URL = f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/{LLAMA_ZIP}"
# Two sizes of Gemma 3 (ggml-org, 4-bit). "large" translates chat noticeably better but needs about
# 8 GB of RAM and is slower; "small" fits in about 3 GB.
MODELS = {
    "large": {"file": "gemma-3-12b-it-Q4_K_M.gguf", "repo": "ggml-org/gemma-3-12b-it-GGUF",
              "name": "gemma-3-12b-it", "min_bytes": 6_500_000_000, "download_mb": 7300, "ram_gb": 8},
    "small": {"file": "gemma-3-4b-it-Q4_K_M.gguf", "repo": "ggml-org/gemma-3-4b-it-GGUF",
              "name": "gemma-3-4b-it", "min_bytes": 2_000_000_000, "download_mb": 2600, "ram_gb": 3},
}
DEFAULT_MODEL = "large"
# The chosen model (select()); module values so the rest of the code reads them in one place.
MODEL_KEY = MODEL_FILE = MODEL_URL = MODEL_NAME = ""
MODEL_MIN_BYTES = DOWNLOAD_MB = RAM_GB = 0


def select(key: str | None) -> str:
    """Chooses the model by key ("large" / "small"); an unknown key chooses the default."""
    global MODEL_KEY, MODEL_FILE, MODEL_URL, MODEL_NAME, MODEL_MIN_BYTES, DOWNLOAD_MB, RAM_GB
    MODEL_KEY = key if key in MODELS else DEFAULT_MODEL
    model = MODELS[MODEL_KEY]
    MODEL_FILE, MODEL_NAME = model["file"], model["name"]
    MODEL_URL = f"https://huggingface.co/{model['repo']}/resolve/main/{MODEL_FILE}"
    MODEL_MIN_BYTES, DOWNLOAD_MB, RAM_GB = model["min_bytes"], model["download_mb"], model["ram_gb"]
    return MODEL_KEY


select(DEFAULT_MODEL)
SERVER_EXE = "tf-llama-server.exe"
HOST, PORT = "127.0.0.1", 8573
BASE_URL = f"http://{HOST}:{PORT}/v1"
CONTEXT = 4096                                       # two slots of 2048: chat lines and quest texts fit
CHUNK = 1 << 20

_process: subprocess.Popen | None = None
_lock = threading.Lock()


class LocalAIError(Exception):
    pass


def base_dir() -> str:
    root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    path = os.path.join(root, "PolyglotChatTranslator", "local-ai")
    # The program was called TranslateForever before: a model downloaded then (several GB) is moved, not
    # downloaded again.
    old = os.path.join(root, "TranslateForever", "local-ai")
    if not os.path.isdir(path) and os.path.isdir(old):
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            os.replace(old, path)
        except OSError:
            pass
    return path


def server_path(root: str | None = None) -> str:
    return os.path.join(root or base_dir(), "llama", SERVER_EXE)


def log_path(root: str | None = None) -> str:
    """llama.cpp's own output, for troubleshooting (overwritten at every start)."""
    return os.path.join(root or base_dir(), "server.log")


def model_path(root: str | None = None) -> str:
    return os.path.join(root or base_dir(), MODEL_FILE)


def installed(root: str | None = None) -> bool:
    model = model_path(root)
    return os.path.isfile(server_path(root)) and os.path.isfile(model) and os.path.getsize(model) >= MODEL_MIN_BYTES


def settings() -> dict:
    """Settings for the OpenAI compatible part of the translator."""
    return {"base_url": BASE_URL, "model": MODEL_NAME, "api_key": "", "extra": {"temperature": 0}}


def threads() -> int:
    """At most half of the cores, so the game keeps enough CPU time."""
    return max(2, min(8, (os.cpu_count() or 4) // 2))


def _download(url: str, target: str, progress=None, opener=urllib.request.urlopen) -> None:
    """Downloads url to target. An interrupted download (.part) is resumed."""
    part = target + ".part"
    have = os.path.getsize(part) if os.path.exists(part) else 0
    headers = {"User-Agent": "PolyglotChatTranslator"}
    if have:
        headers["Range"] = f"bytes={have}-"
    try:
        response = opener(urllib.request.Request(url, headers=headers), timeout=60)
    except Exception as exc:  # noqa: BLE001
        raise LocalAIError(f"{url}: {exc}") from exc
    with response:
        status = getattr(response, "status", 200)
        if have and status != 206:                    # server does not resume: start over
            have = 0
        total = int(response.headers.get("Content-Length") or 0) + have
        with open(part, "ab" if have else "wb") as f:
            done = have
            while True:
                block = response.read(CHUNK)
                if not block:
                    break
                f.write(block)
                done += len(block)
                if progress:
                    progress(done, total)
    if total and os.path.getsize(part) < total:
        raise LocalAIError("Download incomplete")
    os.replace(part, target)


def install(progress=None, root: str | None = None, opener=urllib.request.urlopen) -> None:
    """Downloads llama.cpp and the model. progress(step, done, total) with step "llama" or "model"."""
    root = root or base_dir()
    os.makedirs(root, exist_ok=True)
    if not os.path.isfile(server_path(root)):
        archive = os.path.join(root, LLAMA_ZIP)
        _download(LLAMA_URL, archive, progress and (lambda d, t: progress("llama", d, t)), opener)
        folder = os.path.join(root, "llama")
        shutil.rmtree(folder, ignore_errors=True)
        try:
            with zipfile.ZipFile(archive) as z:
                z.extractall(folder)
        except zipfile.BadZipFile as exc:
            os.remove(archive)
            raise LocalAIError("The llama.cpp archive is damaged") from exc
        found = None
        for dirpath, _dirs, files in os.walk(folder):
            if "llama-server.exe" in files:
                found = dirpath
                break
        if not found:
            raise LocalAIError("llama-server.exe is missing from the archive")
        if found != folder:                           # move the contents of a subfolder up
            for name in os.listdir(found):
                shutil.move(os.path.join(found, name), os.path.join(folder, name))
        shutil.copyfile(os.path.join(folder, "llama-server.exe"), server_path(root))
        os.remove(archive)
    if not installed(root):
        _download(MODEL_URL, model_path(root), progress and (lambda d, t: progress("model", d, t)), opener)
        if os.path.getsize(model_path(root)) < MODEL_MIN_BYTES:
            os.remove(model_path(root))
            raise LocalAIError("The model file is too small")


def command(root: str | None = None) -> list[str]:
    return [server_path(root), "-m", model_path(root), "--host", HOST, "--port", str(PORT),
            "-c", str(CONTEXT), "-t", str(threads()), "-ngl", "0", "--alias", MODEL_NAME, "--no-webui",
            # Two slots: the language question and the translation each keep their long instruction cached,
            # so only the new chat line is computed. Gemma uses sliding-window attention, whose cache can
            # only be reused with --swa-full; 8-bit cache entries keep that small. No mmap: the model is
            # held once in RAM instead of being counted twice next to its repacked copy.
            "-np", "2", "-b", "256", "-ub", "256", "--cache-ram", "0", "--load-mode", "none",
            "--swa-full", "-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0"]


def running_model(timeout: float = 1.0) -> str:
    """Name (alias) of the model the server on our port serves, "" if none answers."""
    try:
        with urllib.request.urlopen(f"http://{HOST}:{PORT}/v1/models", timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8") or "{}").get("data") or []
            return str(data[0].get("id", "")) if data else ""
    except Exception:  # noqa: BLE001
        return ""


def healthy(timeout: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{PORT}/health", timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8") or "{}").get("status") == "ok"
    except Exception:  # noqa: BLE001
        return False


def start(wait: float = 120.0, root: str | None = None) -> None:
    """Starts llama.cpp (unless one already answers on the port) and waits until the model is loaded."""
    global _process
    with _lock:
        if healthy():
            if running_model() in ("", MODEL_NAME):
                return
            _stop_locked()                            # another size is running: restart with the chosen one
            _kill_strays()
        if not installed(root):
            raise LocalAIError("The local AI is not set up")
        if _process is None or _process.poll() is not None:
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
            with open(log_path(root), "wb") as log:
                _process = subprocess.Popen(command(root), cwd=os.path.dirname(server_path(root)),
                                            stdin=subprocess.DEVNULL, stdout=log,
                                            stderr=subprocess.STDOUT, creationflags=flags)
        process = _process
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        if healthy():
            return
        if process.poll() is not None:
            raise LocalAIError(f"llama.cpp stopped (code {process.returncode})")
        time.sleep(0.5)
    raise LocalAIError("llama.cpp does not answer")


def _stop_locked() -> None:
    global _process
    if _process is not None and _process.poll() is None:
        _process.terminate()
        try:
            _process.wait(5)
        except subprocess.TimeoutExpired:
            _process.kill()
    _process = None


def _kill_strays() -> None:
    """A server left over from an earlier run of the program (only our renamed exe is touched)."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/IM", SERVER_EXE], capture_output=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        time.sleep(1)


def stop() -> None:
    with _lock:
        _stop_locked()


def remove(root: str | None = None) -> None:
    stop()
    shutil.rmtree(root or base_dir(), ignore_errors=True)
