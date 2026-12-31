"""Fork: built-in local AI, no internet needed.

One click in the settings downloads two things once into %LOCALAPPDATA%\\PolyglotChatTranslator\\local-ai:
- llama.cpp (MIT) for Windows from GitHub: the processor build, or the Vulkan build when the AI may use
  graphics memory;
- one of the models in MODELS (Gemma 4 under Apache-2.0, Gemma 3 under Google's Gemma Terms of Use),
  4-bit, from Hugging Face.
After that the program starts llama.cpp in the background (few threads, below normal priority so the game
stays smooth) and talks to it like any OpenAI compatible service on 127.0.0.1. By default it runs on the
processor only; with a chosen amount of graphics memory as many layers as fit go to the graphics card.

The exe is stored as tf-llama-server.exe so the installer can stop exactly this process without
touching any other llama.cpp on the computer.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.request
import logging
import zipfile

log = logging.getLogger(__name__)

LLAMA_TAG = "b12939"
# Two builds of llama.cpp: processor only, and Vulkan for any graphics card (NVIDIA, AMD, Intel) without
# further downloads. The Vulkan build is only fetched when graphics memory is given to the AI.
LLAMA_BUILDS = {"cpu": "cpu-x64", "gpu": "vulkan-x64", "cuda": "cuda-12.4-x64"}
# Fork: NVIDIA's own runtime (CUDA) is usually faster on NVIDIA cards than Vulkan, but needs its
# libraries next to the program: one extra download, only fetched when it is chosen.
CUDART_ZIP = "cudart-llama-bin-win-cuda-12.4-x64.zip"
CUDA_MB = 770                                        # both archives together
GPU_KINDS = ("auto", "nvidia")                       # auto: Vulkan, works on every card
GPU_KIND = "auto"
# Fork: the card the player chose by name, "" = automatic. The name, not the number: Windows, Vulkan and
# CUDA each count the cards in their own order. A second card of the same name is saved as "<name> #2".
CARD = ""
# The models to choose from, all 4-bit (Q4_K_M). "ram_gb" is the memory in use while it runs (on the
# processor: RAM; with a graphics card the offloaded part sits in graphics memory instead).
# "large" and "small" keep their keys from earlier versions (saved settings, files already downloaded).
# "pattern": the file is looked up in the repository's file list (its exact name is the uploader's choice).
MODELS = {
    "g4-e2b": {"file": "gemma-4-E2B-it-Q4_K_M.gguf", "repo": "bartowski/google_gemma-4-E2B-it-GGUF",
               "pattern": "Q4_K_M.gguf", "name": "gemma-4-e2b-it", "title": "Gemma 4 E2B",
               "min_bytes": 2_400_000_000, "download_mb": 3200, "ram_gb": 4, "license": "Apache-2.0"},
    "g4-e4b": {"file": "gemma-4-E4B-it-Q4_K_M.gguf", "repo": "bartowski/google_gemma-4-E4B-it-GGUF",
               "pattern": "Q4_K_M.gguf", "name": "gemma-4-e4b-it", "title": "Gemma 4 E4B",
               "min_bytes": 4_000_000_000, "download_mb": 5100, "ram_gb": 6, "license": "Apache-2.0"},
    "g4-12b": {"file": "gemma-4-12B-it-Q4_K_M.gguf", "repo": "bartowski/gemma-4-12B-it-GGUF",
               "pattern": "Q4_K_M.gguf", "name": "gemma-4-12b-it", "title": "Gemma 4 12B",
               "min_bytes": 6_500_000_000, "download_mb": 7700, "ram_gb": 9, "license": "Apache-2.0"},
    "g4-26b": {"file": "gemma-4-26B-A4B-it-Q4_K_M.gguf", "repo": "bartowski/google_gemma-4-26B-A4B-it-GGUF",
               "pattern": "Q4_K_M.gguf", "name": "gemma-4-26b-a4b-it", "title": "Gemma 4 26B",
               "min_bytes": 14_000_000_000, "download_mb": 17100, "ram_gb": 19, "license": "Apache-2.0"},
    "large": {"file": "gemma-3-12b-it-Q4_K_M.gguf", "repo": "ggml-org/gemma-3-12b-it-GGUF",
              "name": "gemma-3-12b-it", "title": "Gemma 3 12B",
              "min_bytes": 6_500_000_000, "download_mb": 7300, "ram_gb": 8, "license": "Gemma"},
    "small": {"file": "gemma-3-4b-it-Q4_K_M.gguf", "repo": "ggml-org/gemma-3-4b-it-GGUF",
              "name": "gemma-3-4b-it", "title": "Gemma 3 4B",
              "min_bytes": 2_000_000_000, "download_mb": 2600, "ram_gb": 3, "license": "Gemma"},
}
DEFAULT_MODEL = "large"
GPU_CHOICES = (99, 0, 1, 2, 3, 4, 6, 8, 12, 16, 24)  # GB of graphics memory for the AI; 0 = processor only
GPU_AUTO = 99                                        # fork: as much as is free when the model starts (default)
# The chosen model (select()); module values so the rest of the code reads them in one place.
MODEL_KEY = MODEL_FILE = MODEL_URL = MODEL_NAME = ""
MODEL_MIN_BYTES = DOWNLOAD_MB = RAM_GB = GPU_GB = 0


# A second model for the player's own messages (translation into other languages, spelling, roleplay), so
# incoming chat can use a fast model and outgoing text a more careful one. "" = one model does both.
# It runs as a second llama.cpp on its own port, on the processor; both models are in memory then.
OUT_KEY = ""
# The second model is only needed while the player writes. On demand (the default) it is loaded with the
# first own message and unloaded again after OUT_IDLE seconds without one; until it is loaded, own
# messages go to the first model, so nothing waits.
OUT_ON_DEMAND = True
OUT_IDLE = 300.0
_out_used = 0.0                                      # time.monotonic() of the last own message
_out_loading = False
# "One at a time": while the second model is loaded it also translates the incoming chat, and the chat
# model is stopped to free its memory. When the second model is unloaded, the chat model comes back.
# Costs speed where the second model is the slower one; meant for computers short of memory.
OUT_EXCLUSIVE = False
_parked = False                                      # the chat model is stopped, the second one answers all
_switching = False                                   # between the two: neither answers for a moment


CPU_LEVELS = ("low", "medium", "high")
CPU_LEVEL = "medium"                                 # how much of the processor the models may use


def threads(level: str | None = None) -> int:
    """Processor threads for a model. medium (the default): half of the cores, at most 8, so the game
    keeps enough CPU time. low: a quarter. high: three quarters, at most 16."""
    cores = os.cpu_count() or 4
    level = level or CPU_LEVEL
    if level == "low":
        return max(2, min(4, cores // 4))
    if level == "high":
        return max(2, min(16, cores * 3 // 4))
    return max(2, min(8, cores // 2))


def _cpu_mark() -> str:
    """Part of the served name, so that a server started with another setting is restarted."""
    mark = "" if CPU_LEVEL == "medium" else "-cpu" + CPU_LEVEL
    mark += "-cuda" if GPU_KIND == "nvidia" else ""       # fork: another runtime is another server
    return mark + ("-on-" + _plain(CARD).replace(" ", "-") if CARD and GPU_GB else "")   # and so is another card


def select(key: str | None, gpu_gb=0, out_key: str | None = None) -> str:
    """Chooses the model by key and how many GB of graphics memory it may use (0: processor only).
    An unknown key chooses the default. out_key: the model for the player's own messages, if another."""
    global MODEL_KEY, MODEL_FILE, MODEL_URL, MODEL_NAME, MODEL_MIN_BYTES, DOWNLOAD_MB, RAM_GB, GPU_GB, OUT_KEY
    MODEL_KEY = key if key in MODELS else DEFAULT_MODEL
    OUT_KEY = out_key if out_key in MODELS and out_key != MODEL_KEY else ""
    model = MODELS[MODEL_KEY]
    try:
        GPU_GB = max(0, int(gpu_gb or 0))
    except (TypeError, ValueError):
        GPU_GB = 0
    MODEL_FILE = model["file"]
    # The served name tells a running server's model and graphics setting apart (start() restarts on a change).
    MODEL_NAME = model["name"] + (f"-gpu{GPU_GB}" if GPU_GB else "") + _cpu_mark()
    MODEL_URL = f"https://huggingface.co/{model['repo']}/resolve/main/{MODEL_FILE}"
    MODEL_MIN_BYTES, DOWNLOAD_MB, RAM_GB = model["min_bytes"], model["download_mb"], model["ram_gb"]
    return MODEL_KEY


select(DEFAULT_MODEL)
SERVER_EXE = "tf-llama-server.exe"
HOST, PORT = "127.0.0.1", 8573
OUT_PORT = PORT + 1
BASE_URL = f"http://{HOST}:{PORT}/v1"
CONTEXT = 4096                                       # two slots of 2048: chat lines and quest texts fit
CHUNK = 1 << 20

_processes: dict[int, subprocess.Popen] = {}         # port -> the llama.cpp this program started
_lock = threading.Lock()


def _second(out: bool) -> bool:
    return bool(out and OUT_KEY)


def _key(out: bool = False) -> str:
    return OUT_KEY if _second(out) else MODEL_KEY


def _port(out: bool = False) -> int:
    return OUT_PORT if _second(out) else PORT


def _out_on_gpu() -> bool:
    """One at a time with graphics memory chosen: the chat model is unloaded before the second one
    loads, so the second one can use the graphics memory the chat model gives back."""
    return bool(OUT_EXCLUSIVE and GPU_GB and OUT_KEY)


def _alias(out: bool = False) -> str:
    if _second(out):
        # the name tells a server started without graphics memory apart (start() restarts on a change)
        return MODELS[OUT_KEY]["name"] + "-out" + (f"-gpu{GPU_GB}" if _out_on_gpu() else "") + _cpu_mark()
    return MODEL_NAME


def _min_bytes(out: bool = False) -> int:
    return MODELS[OUT_KEY]["min_bytes"] if _second(out) else MODEL_MIN_BYTES


def missing_mb(root: str | None = None) -> int:
    """Megabytes still to download for the chosen model or models."""
    models = sum(MODELS[_key(out)]["download_mb"] for out in ((False, True) if OUT_KEY else (False,))
                 if not installed(root, out))
    if build() == "cuda" and not os.path.isfile(server_path(root)):
        models += CUDA_MB
    return models


def ram_gb() -> int:
    """Memory in use while the chosen model or models run."""
    return RAM_GB + (MODELS[OUT_KEY]["ram_gb"] if OUT_KEY else 0)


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


def build() -> str:
    if not GPU_GB:
        return "cpu"
    return "cuda" if GPU_KIND == "nvidia" else "gpu"


def llama_dir(root: str | None = None) -> str:
    return os.path.join(root or base_dir(), {"cpu": "llama", "gpu": "llama-vulkan", "cuda": "llama-cuda"}[build()])


def llama_zip() -> str:
    return f"llama-{LLAMA_TAG}-bin-win-{LLAMA_BUILDS[build()]}.zip"


def llama_url() -> str:
    return f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/{llama_zip()}"


def server_path(root: str | None = None) -> str:
    return os.path.join(llama_dir(root), SERVER_EXE)


def log_path(root: str | None = None, out: bool = False) -> str:
    """llama.cpp's own output, for troubleshooting (overwritten at every start)."""
    return os.path.join(root or base_dir(), "server-out.log" if _second(out) else "server.log")


def model_path(root: str | None = None, out: bool = False) -> str:
    return os.path.join(root or base_dir(), MODELS[_key(out)]["file"])


def installed(root: str | None = None, out: bool = False) -> bool:
    model = model_path(root, out)
    return (os.path.isfile(server_path(root)) and os.path.isfile(model)
            and os.path.getsize(model) >= _min_bytes(out))


def installed_all(root: str | None = None) -> bool:
    return installed(root) and (not OUT_KEY or installed(root, True))


def settings(out: bool = False) -> dict:
    """Settings for the OpenAI compatible part of the translator (out: the model for own messages)."""
    return {"base_url": f"http://{HOST}:{_port(out)}/v1", "model": _alias(out), "api_key": "",
            "extra": {"temperature": 0}}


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


def model_url(opener=urllib.request.urlopen, out: bool = False) -> str:
    """Download address of the chosen model. For a model with a "pattern" the repository's file list is
    asked for the matching file; if that fails the expected name is tried."""
    model = MODELS[_key(out)]
    pattern = model.get("pattern")
    if pattern:
        try:
            request = urllib.request.Request(f"https://huggingface.co/api/models/{model['repo']}",
                                             headers={"User-Agent": "PolyglotChatTranslator"})
            with opener(request, timeout=30) as response:
                names = [str(f.get("rfilename", "")) for f in json.loads(response.read().decode("utf-8")).get("siblings") or []]
            names = [n for n in names if n.endswith(pattern) and "/" not in n and "mmproj" not in n.lower()]
            if names:
                return f"https://huggingface.co/{model['repo']}/resolve/main/{sorted(names, key=len)[0]}"
        except Exception:  # noqa: BLE001
            pass
    return f"https://huggingface.co/{model['repo']}/resolve/main/{model['file']}"


def model_layers(path: str) -> int:
    """Number of layers of a GGUF model (its "<architecture>.block_count"), 0 if it cannot be read."""
    import struct
    sizes = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}

    def text(f) -> bytes:
        (n,) = struct.unpack("<Q", f.read(8))
        if n > 1 << 24:
            raise ValueError("string too long")
        return f.read(n)

    def skip(f, kind: int) -> None:
        if kind == 8:
            text(f)
        elif kind == 9:
            item, count = struct.unpack("<IQ", f.read(12))
            if item in sizes:
                f.seek(sizes[item] * count, 1)
            else:
                for _ in range(count):
                    skip(f, item)
        else:
            f.seek(sizes[kind], 1)
    try:
        with open(path, "rb") as f:
            if f.read(4) != b"GGUF":
                return 0
            _version, _tensors, pairs = struct.unpack("<IQQ", f.read(20))
            for _ in range(min(pairs, 4096)):
                key = text(f)
                (kind,) = struct.unpack("<I", f.read(4))
                if key.endswith(b".block_count") and kind in (4, 5, 10, 11):
                    raw = f.read(sizes[kind])
                    return int.from_bytes(raw, "little")
                skip(f, kind)
    except (OSError, ValueError, KeyError, struct.error):
        pass
    return 0


GPU_RESERVE_MB = 512                                 # left free for the game and the driver
# Fork: share of the chosen graphics memory that is really used. When the game needs the card's memory,
# Windows moves the model into normal memory and the card reads a line at a few words a second, far
# slower than the processor. Seen twice in three requests, the share is halved, then the card is left.
GPU_SCALE = 1.0
SLOW_PROMPT = 25.0                                   # words (tokens) a second the card reads at least
_speeds: list[bool] = []


DEVICE = ""                                           # fork: the graphics card llama.cpp is told to use
ON_CARD = ""                                          # the card the chat model was started on, "" = processor
CARD_MISSING = False                                  # the chosen card was not there at the last look
_seen = ""                                            # name of the card found by the last look
# Names of dedicated cards; an integrated graphics unit shares the system memory and is much slower.
DEDICATED = re.compile(r"nvidia|geforce|rtx|gtx|quadro|radeon rx|radeon pro|arc a|arc b", re.I)


def devices(output: str) -> list[tuple[str, str, int]]:
    """(device, name, free MiB) from llama-server --list-devices, e.g. "  Vulkan0: NVIDIA ... (8192 MiB, 7458 MiB free)"."""
    return [(dev, name.strip(), int(free)) for dev, name, free in
            re.findall(r"^\s*([A-Za-z]+\d+): (.+?) \(\d+ MiB, (\d+) MiB free\)", output, re.M)]


def _plain(name: str) -> str:
    """A card's name without marks and case: Windows and Vulkan write "(TM)" and spaces differently."""
    return " ".join(re.findall(r"[a-z0-9]+", re.sub(r"\((r|tm|c)\)", " ", name.lower())))


def numbered(names) -> list[str]:
    """Card names with " #2", " #3" behind a repeated one, so that every card has a name of its own."""
    seen: dict[str, int] = {}
    result = []
    for name in names:
        count = seen[_plain(name)] = seen.get(_plain(name), 0) + 1
        result.append(name if count == 1 else f"{name} #{count}")
    return result


def best_device(found: list[tuple[str, str, int]]) -> tuple[str, str, int] | None:
    """The card to use: the chosen one (CARD); without a choice, or when it is not there, a dedicated one
    before an integrated one, then the one with most free memory."""
    if not found:
        return None
    if CARD:
        for device, name in zip(found, numbered(d[1] for d in found)):
            if _plain(name) == _plain(CARD):
                return device
    return max(found, key=lambda d: (bool(DEDICATED.search(d[1])), d[2]))


def free_gpu_mb(root: str | None = None, runner=subprocess.run) -> int | None:
    """Free graphics memory in MiB of the card to use (best_device) as llama.cpp sees it, or None
    if it cannot be read. The game holds part of the graphics memory; without this check a model that
    asks for more than is free spills into shared system memory over the bus and gets much slower
    than on the processor alone."""
    global DEVICE, CARD_MISSING, _seen
    DEVICE = _seen = ""                                  # a number from an earlier look may be another card now
    CARD_MISSING = False
    try:
        result = runner([server_path(root), "--list-devices"], capture_output=True, text=True, timeout=20,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    output = (result.stdout or "") + (result.stderr or "")
    found = devices(output)
    best = best_device(found)
    if CARD and "Available devices" in output:
        CARD_MISSING = _plain(CARD) not in [_plain(name) for name in numbered(d[1] for d in found)]
    if best:
        if len(found) > 1:
            DEVICE = best[0]                             # never split a model over two cards
        _seen = best[1]
        log.warning("graphics cards: %s; chosen: %s%s; using %s %s", "; ".join(f"{d} {n} ({f} MiB free)" for d, n, f in found),
                    CARD or "automatic", " (not found)" if CARD_MISSING else "", best[0], best[1])
        return best[2]
    return 0 if "Available devices" in output else None   # it ran and found no graphics card


def gpu_layers(root: str | None = None, out: bool = False, free_mb=None, path: str | None = None) -> str:
    """The -ngl value: how many layers go to the graphics card for the chosen amount of graphics memory.
    About 15 % of it, at least 0.4 GB, is left for the context and working buffers. A second model for
    own messages stays on the processor: the graphics memory belongs to the one that reads the chat.
    Only with "one at a time" it gets that memory, because the chat model is unloaded then."""
    if not GPU_GB or GPU_SCALE <= 0 or (_second(out) and not _out_on_gpu()):
        return "0"
    path = path or model_path(root, out)
    try:
        size = os.path.getsize(path)
    except OSError:
        return "0"
    layers = model_layers(path)
    chosen = GPU_GB * (1 << 30)
    free = (free_mb if free_mb is not None else free_gpu_mb(root))
    if (GPU_GB == GPU_AUTO or CARD) and free is None:    # nothing could be measured: with a chosen card the
        free = 0                                         # model must not end up on the one the game uses
    if free is not None:                                 # fork: never more than is free right now
        chosen = min(chosen, max(0, free - GPU_RESERVE_MB) * (1 << 20))
    chosen = int(chosen * GPU_SCALE)
    usable = max(0.0, chosen - max(0.4 * (1 << 30), 0.15 * chosen))
    if usable >= size and layers:
        result = "all"
    else:
        result = str(max(0, int((layers + 1) * usable / size))) if layers else "0"
    log.warning("graphics memory: chosen %s, free %s MiB, %s of %s layers on the graphics card",
                "automatic" if GPU_GB == GPU_AUTO else "%s GB" % GPU_GB, "unknown" if free is None else free, result, layers or "?")
    return result


SLOW_ANSWER = 8.0                                     # words (tokens) a second it writes at least


def note_speed(prompt_n, prompt_ms, out: bool = False, restart=None, predicted_n=0, predicted_ms=0,
               timed_out: bool = False) -> bool:
    """Fork: called after each answer of the chat model with llama.cpp's timings (or timed_out when no
    answer came in time). Slow is: reading under SLOW_PROMPT or writing under SLOW_ANSWER tokens a second.
    Returns True when the graphics card was found too slow and the model is being restarted with less of
    it (in the background)."""
    global GPU_SCALE
    try:
        n, ms = int(prompt_n or 0), float(prompt_ms or 0)
        pn, pms = int(predicted_n or 0), float(predicted_ms or 0)
    except (TypeError, ValueError):
        return False
    if out or not GPU_GB or GPU_SCALE <= 0:
        return False
    slow_read = n >= 30 and ms > 0 and n * 1000.0 / ms < SLOW_PROMPT
    slow_write = pn >= 4 and pms > 0 and pn * 1000.0 / pms < SLOW_ANSWER
    if not (timed_out or slow_read or slow_write or (n >= 30 and ms > 0) or (pn >= 4 and pms > 0)):
        return False                                     # too short to judge
    _speeds.append(bool(timed_out or slow_read or slow_write))
    del _speeds[:-3]
    if _speeds.count(True) < 2:
        return False
    _speeds.clear()
    GPU_SCALE = 0.5 if GPU_SCALE >= 1.0 else 0.0
    log.warning("graphics card too slow next to the game (%s): now %d %% of the graphics memory",
                "no answer in time" if timed_out else "reads %.1f, writes %.1f tokens/s" % (
                    n * 1000.0 / ms if ms > 0 else 0, pn * 1000.0 / pms if pms > 0 else 0), GPU_SCALE * 100)
    threading.Thread(target=restart or (lambda: (stop(), start(second=False))), daemon=True,
                     name="gpu-backoff").start()
    return True


def install(progress=None, root: str | None = None, opener=urllib.request.urlopen) -> None:
    """Downloads llama.cpp and the model. progress(step, done, total) with step "llama" or "model"."""
    root = root or base_dir()
    os.makedirs(root, exist_ok=True)
    if not os.path.isfile(server_path(root)):
        archive = os.path.join(root, llama_zip())
        _download(llama_url(), archive, progress and (lambda d, t: progress("llama", d, t)), opener)
        folder = llama_dir(root)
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
        if build() == "cuda":                           # fork: NVIDIA's libraries go next to the program
            runtime = os.path.join(root, CUDART_ZIP)
            _download(f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/{CUDART_ZIP}", runtime,
                      progress and (lambda d, t: progress("llama", d, t)), opener)
            try:
                with zipfile.ZipFile(runtime) as z:
                    for member in z.namelist():
                        if member.lower().endswith(".dll"):
                            with z.open(member) as src, open(os.path.join(folder, os.path.basename(member)), "wb") as dst:
                                shutil.copyfileobj(src, dst)
            except zipfile.BadZipFile as exc:
                os.remove(runtime)
                raise LocalAIError("The CUDA archive is damaged") from exc
            os.remove(runtime)
        shutil.copyfile(os.path.join(folder, "llama-server.exe"), server_path(root))
        os.remove(archive)
    for out in ((False, True) if OUT_KEY else (False,)):
        if not installed(root, out):
            _download(model_url(opener, out), model_path(root, out),
                      progress and (lambda d, t: progress("model", d, t)), opener)
            if os.path.getsize(model_path(root, out)) < _min_bytes(out):
                os.remove(model_path(root, out))
                raise LocalAIError("The model file is too small")


# Fork: one setup at a time for the whole program, so the settings window can be closed while it runs.
SETUP = {"running": False, "step": "", "pct": 0, "error": ""}
_setup_lock = threading.Lock()


def setup_running() -> bool:
    return bool(SETUP["running"])


def setup_start(on_progress=None, on_done=None, root: str | None = None,
                opener=urllib.request.urlopen, background: bool = True) -> bool:
    """Downloads what is missing in the background. False when a setup is already running.

    on_progress(step, pct) is called once per percent, on_done(error) at the end ("" = fine).
    """
    with _setup_lock:
        if SETUP["running"]:
            return False
        SETUP.update(running=True, step="llama", pct=0, error="")

    def progress(step, done, total):
        pct = int(done * 100 / total) if total else 0
        if step == SETUP["step"] and pct == SETUP["pct"]:
            return
        SETUP.update(step=step, pct=pct)
        if on_progress:
            on_progress(step, pct)

    def work():
        error = ""
        try:
            install(progress, root, opener)
        except Exception as exc:  # noqa: BLE001
            error = str(exc) or exc.__class__.__name__
        SETUP.update(running=False, error=error)
        if on_done:
            on_done(error)

    if background:
        threading.Thread(target=work, daemon=True, name="local-ai-setup").start()
    else:
        work()
    return True


def command(root: str | None = None, out: bool = False) -> list[str]:
    # The model for own messages runs on the processor, where a cancelled request only stops between
    # two batches: small batches let it stop within a few seconds instead of blocking the first model.
    global ON_CARD
    layers = gpu_layers(root, out)
    if not _second(out):
        ON_CARD = _seen if layers != "0" else ""
    return _command(root, model_path(root, out), _port(out), _alias(out), layers, "64" if out else "256")


def _command(root, path: str, port: int, alias: str, layers: str, batch: str) -> list[str]:
    device = ["--device", DEVICE] if DEVICE and layers != "0" else []
    if CARD and GPU_GB and layers == "0":
        # Fork: without this llama.cpp also computes long texts of a model on the processor on the first
        # card it finds, which may be the one the player keeps for the game.
        device = ["--device", "none"]
    return [server_path(root), "-m", path, "--host", HOST, "--port", str(port)] + device + [
            "-c", str(CONTEXT), "-t", str(threads()), "-ngl", layers, "-fit", "off",
            "--alias", alias, "--no-webui",
            # Two slots: the language question and the translation each keep their long instruction cached,
            # so only the new chat line is computed. Gemma uses sliding-window attention, whose cache can
            # only be reused with --swa-full; 8-bit cache entries keep that small. No mmap: the model is
            # held once in RAM instead of being counted twice next to its repacked copy.
            "-np", "2", "-b", batch, "-ub", batch, "--cache-ram", "0", "--load-mode", "none",
            "--swa-full", "-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0",
            # Gemma 4 thinks before it answers unless told not to: a chat line then took 15 to 30 seconds
            # instead of one or two, and the largest one never finished in time.
            "--reasoning", "off"]


BENCH_PORT = PORT + 3
BENCH_LINES = ("Wer kommt mit in die Instanz? Wir brauchen noch einen Heiler.",
               "Danke für die Hilfe, ich muss jetzt kurz reppen und bin gleich wieder da.")
BENCH_CHAT_SECONDS = 3.0                             # a chat line should be there within this
BENCH_OWN_SECONDS = 10.0                             # an own message may take a little longer


def bench_keys(root: str | None = None) -> list[str]:
    """Fork: the downloaded models, smallest first."""
    found = [key for key, m in MODELS.items()
             if os.path.exists(os.path.join(root or base_dir(), m["file"]))
             and os.path.getsize(os.path.join(root or base_dir(), m["file"])) >= m["min_bytes"]]
    return sorted(found, key=lambda key: MODELS[key]["download_mb"])


def _bench_request(system: str, line: str, timeout: float) -> tuple[float, dict]:
    body = json.dumps({"model": "bench", "max_tokens": 96, "messages": [
        {"role": "system", "content": system}, {"role": "user", "content": line}]}).encode("utf-8")
    request = urllib.request.Request(f"http://{HOST}:{BENCH_PORT}/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"})
    began = time.monotonic()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    return time.monotonic() - began, (result.get("timings") or {})


def benchmark(system: str, root: str | None = None, progress=None, keys=None, load_wait: float = 240.0,
              line_wait: float = 90.0) -> list[dict]:
    """Fork: tries every downloaded model on this computer, with the chosen processor and graphics
    memory settings, while the game may run: one warm-up line, then one measured line. The running
    models are stopped meanwhile; the caller starts them again. One dict per model."""
    results = []
    with _lock:
        _stop_locked()
    for number, key in enumerate(keys or bench_keys(root)):
        model = MODELS[key]
        if progress:
            progress(number, model["title"])
        path = os.path.join(root or base_dir(), model["file"])
        layers = gpu_layers(root, path=path) if GPU_GB else "0"
        entry = {"key": key, "title": model["title"], "ram_gb": model["ram_gb"], "layers": layers,
                 "seconds": None, "per_second": None, "error": ""}
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
        process = None
        try:
            with open(os.path.join(root or base_dir(), "bench.log"), "wb") as output:
                process = subprocess.Popen(
                    _command(root, path, BENCH_PORT, "bench", layers, "256"), cwd=os.path.dirname(server_path(root)),
                    stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, creationflags=flags)
            deadline = time.monotonic() + load_wait
            while not _healthy_port(BENCH_PORT):
                if process.poll() is not None:
                    raise LocalAIError(f"llama.cpp stopped (code {process.returncode})")
                if time.monotonic() > deadline:
                    raise LocalAIError("llama.cpp does not answer")
                time.sleep(0.5)
            _bench_request(system, BENCH_LINES[0], line_wait)
            seconds, timings = _bench_request(system, BENCH_LINES[1], line_wait)
            entry["seconds"] = round(seconds, 1)
            entry["per_second"] = round(float(timings.get("predicted_per_second") or 0), 1)
        except (OSError, ValueError, LocalAIError) as exc:
            entry["error"] = str(exc) or type(exc).__name__
        finally:
            if process is not None:
                _end(process)
        log.warning("benchmark: %s, %s layers on the graphics card: %s s, %s tokens/s %s", model["title"],
                    layers, entry["seconds"], entry["per_second"], entry["error"])
        results.append(entry)
    return results


def bench_choice(results: list[dict]) -> tuple[str, str]:
    """Fork: the largest model fast enough for chat lines, and the largest fast enough for own messages
    ("" when none is)."""
    fine = [r for r in results if r["seconds"] is not None]
    fine.sort(key=lambda r: MODELS[r["key"]]["download_mb"])
    chat = [r["key"] for r in fine if r["seconds"] <= BENCH_CHAT_SECONDS]
    own = [r["key"] for r in fine if r["seconds"] <= BENCH_OWN_SECONDS]
    return (chat[-1] if chat else ""), (own[-1] if own else "")


def _model_on(port: int, timeout: float = 1.0) -> str:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/v1/models", timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8") or "{}").get("data") or []
            return str(data[0].get("id", "")) if data else ""
    except Exception:  # noqa: BLE001
        return ""


def _healthy_port(port: int, timeout: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/health", timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8") or "{}").get("status") == "ok"
    except Exception:  # noqa: BLE001
        return False


def running_model(timeout: float = 1.0, out: bool = False) -> str:
    """Name (alias) of the model the server on our port serves, "" if none answers."""
    return _model_on(_port(out), timeout)


def healthy(timeout: float = 1.0, out: bool = False) -> bool:
    return _healthy_port(_port(out), timeout)


def memory_gb() -> tuple[float, float] | None:
    """(free, total) physical memory in GB on Windows, None where it cannot be read."""
    try:
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in ("total", "free", "page_total", "page_free",
                                                        "virtual_total", "virtual_free", "extended")]
        status = Status()
        status.length = ctypes.sizeof(Status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return None
        return float(status.free) / 2 ** 30, float(status.total) / 2 ** 30
    except Exception:  # noqa: BLE001 - not Windows, or the call is not there
        return None


OUT_MARGIN_GB = 2            # left free after the second model is loaded
OUT_RETRY = 120.0            # seconds until the memory is looked at again
_out_skipped_at = 0.0
_out_note = ""


def out_note() -> str:
    """Why the second model was not loaded (once), for the program's log and window."""
    global _out_note
    note, _out_note = _out_note, ""
    return note


def out_fits(memory=None, freed: float = 0.0) -> bool:
    """Is there enough free memory for the second model? Loading one that does not fit makes Windows
    swap, and then neither model nor the game answers in time. freed: GB that become free first."""
    memory = memory_gb() if memory is None else memory
    return memory is None or memory[0] + freed >= MODELS[OUT_KEY]["ram_gb"] + OUT_MARGIN_GB


def _first_ram() -> float:
    """Main memory the chat model gives back when it is stopped (its part on the graphics card is not)."""
    return float(max(0, MODELS[MODEL_KEY]["ram_gb"] - GPU_GB))


def _park_first() -> bool:
    """Stops the chat model this program started; the second model answers everything from now on."""
    global _parked
    with _lock:
        process = _processes.pop(PORT, None)
        if process is None:
            return False
        _parked = True
        _end(process)
    return True


def chat_moved(wait: float = 30.0) -> bool:
    """Asked before every incoming text: does the second model translate it at the moment? While the
    two models change places neither answers, so this waits for the change (wait seconds at most)."""
    if not (OUT_EXCLUSIVE and OUT_KEY):
        return False
    deadline = time.monotonic() + wait
    while _switching and time.monotonic() < deadline:
        time.sleep(0.25)
    return _parked


def out_ready(root: str | None = None) -> bool:
    """Called for every own message: is the second model loaded? Notes the use (it stays loaded for
    OUT_IDLE seconds after the last one) and, if it is not loaded, loads it in the background."""
    global _out_used, _out_loading
    if not OUT_KEY:
        return False
    _out_used = time.monotonic()
    if _healthy_port(OUT_PORT, 0.3) and _model_on(OUT_PORT, 0.5) == _alias(True):
        if OUT_EXCLUSIVE and not _parked:
            # Already loaded when "one at a time" was switched on, or the chat model was started again
            # meanwhile: it makes room now. (1.0.15 only did so while the second model was loading.)
            _park_first()
        return True
    global _out_skipped_at, _out_note
    if _out_skipped_at and time.monotonic() - _out_skipped_at < OUT_RETRY:
        return False
    # One at a time: if both do not fit, the chat model makes room before the second one loads.
    # With graphics memory for the second model the chat model always goes first: both cannot have it.
    swap = False
    if not out_fits() or (_out_on_gpu() and not _parked and PORT in _processes):
        swap = bool(OUT_EXCLUSIVE and not _parked and PORT in _processes and out_fits(freed=_first_ram()))
        if not swap:
            _out_skipped_at = time.monotonic()
            _out_note = "memory"
            return False
    _out_skipped_at = 0.0
    global _switching
    with _lock:
        if _out_loading:
            return False
        _out_loading = True
        if swap:
            _switching = True                            # from here on incoming text waits for the change

    def work():
        global _out_loading, _switching, _parked
        try:
            if swap:
                _park_first()
            start(root=root, second=True, first=not (OUT_EXCLUSIVE and _parked))
            if OUT_EXCLUSIVE and not _parked:
                _park_first()                            # both fitted while loading: no moment without a model
        except Exception:  # noqa: BLE001 - own messages keep going to the first model
            if _parked:
                try:
                    start(root=root, second=False)       # the second one did not come up: chat model back
                except Exception:  # noqa: BLE001
                    pass
                _parked = False
        finally:
            _out_loading = False
            _switching = False
    threading.Thread(target=work, daemon=True, name="local-ai-out").start()
    return False


def unload_idle(now: float | None = None) -> bool:
    """Unloads the second model when no own message came for OUT_IDLE seconds. True if it was unloaded."""
    if not (OUT_ON_DEMAND and OUT_KEY) or _out_loading:
        return False
    if (now if now is not None else time.monotonic()) - _out_used < OUT_IDLE:
        return False
    global _parked, _switching
    with _lock:
        process = _processes.pop(OUT_PORT, None)
        if process is None:
            return False
        if _parked:
            _switching = True
        _end(process)
    if _parked:
        try:
            start(second=False)                          # the chat model takes over again
        except Exception:  # noqa: BLE001 - the program's next start of the local AI brings it back
            pass
        finally:
            _parked = False
            _switching = False
    return True


# Fork: the models only take memory while they are needed. KEEP is set by main.pyw while the player's
# character is in the game world and the chat uses the local AI: then the chat model stays loaded. At any
# other time a model is loaded by the first text that needs it (need) and leaves after IDLE seconds
# without use (tidy).
KEEP = False
IDLE = 300.0
LOAD_WAIT = 120.0
ON_LOAD = None                                       # called when a text has to wait for a model to load
_used = float("-inf")                                # time.monotonic() of the last text


def used() -> None:
    global _used
    _used = time.monotonic()


def need(port: int, wait: float = LOAD_WAIT) -> None:
    """Called before every text for the built-in models: loads the one on this port if it is not loaded."""
    out = port == OUT_PORT
    if port not in (PORT, OUT_PORT) or (out and not OUT_KEY) or not installed(out=out):
        return
    used()
    if _healthy_port(port):
        return
    if ON_LOAD is not None and port not in _processes:
        ON_LOAD()
    start(wait=wait, second=out, first=not out)
    used()


def tidy(now: float | None = None) -> str:
    """Called every few seconds: unloads what is no longer needed. Says what was unloaded: "second"
    (the model for own messages), "all" or ""."""
    if KEEP:
        return "second" if unload_idle(now) else ""
    if not _processes or _out_loading or (now if now is not None else time.monotonic()) - _used < IDLE:
        return ""
    stop()
    return "all"


def rest() -> None:
    """Stops the models, also one that an earlier run of the program left behind."""
    with _lock:
        _stop_locked()
        if _healthy_port(PORT, 0.3) or _healthy_port(OUT_PORT, 0.3):
            _kill_strays()


def _end(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(5)
        except subprocess.TimeoutExpired:
            process.kill()


def _priority(process, priority_class: int) -> None:
    """Loaded: the second model runs like the first from now on."""
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(int(process._handle), priority_class)
    except Exception:  # noqa: BLE001 - not Windows, or the process is gone
        pass


def start(wait: float = 120.0, root: str | None = None, second: bool | None = None,
          first: bool = True) -> None:
    """Starts llama.cpp for the chosen model, and a second one for the model for own messages if another
    is chosen (unless they already answer on their ports), and waits until the models are loaded.
    second: also start the second model; by default only when it is not loaded on demand.
    first=False: only the second model (the chat model was stopped to make room for it)."""
    global _parked
    if second is None:
        second = not OUT_ON_DEMAND
    with _lock:
        if first:
            _parked = False                              # the chat model is (back) in charge of the chat
        wanted = ((False,) if first else ()) + ((True,) if OUT_KEY and second else ())
        # Another model answers on a port, or a second server is left that is no longer wanted: all of
        # ours are stopped (strays of an earlier run can only be ended together) and started again.
        wrong = any(_healthy_port(_port(out)) and _model_on(_port(out)) not in ("", _alias(out)) for out in wanted)
        if os.name == "nt" and any(_port(out) not in _processes and _healthy_port(_port(out), 0.3) for out in wanted):
            wrong = True                                 # left by an earlier run: it could never be unloaded
        elif _healthy_port(OUT_PORT, 0.3) and (not OUT_KEY or _model_on(OUT_PORT) not in ("", _alias(True))):
            wrong = True
        elif not OUT_KEY and OUT_PORT in _processes:
            wrong = True
        if wrong:
            _stop_locked()
            _kill_strays()
        if not all(installed(root, out) for out in wanted):
            raise LocalAIError("The local AI is not set up")
        started = []
        for out in wanted:
            port = _port(out)
            if _healthy_port(port):
                continue
            process = _processes.get(port)
            if process is None or process.poll() is not None:
                # The second model loads at idle priority: loaded on demand it otherwise took the processor
                # from the chat model, which answers the message meanwhile (16 tokens took 16 seconds).
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(
                    subprocess, "IDLE_PRIORITY_CLASS" if out else "BELOW_NORMAL_PRIORITY_CLASS", 0)
                with open(log_path(root, out), "wb") as log:
                    process = _processes[port] = subprocess.Popen(
                        command(root, out), cwd=os.path.dirname(server_path(root)), stdin=subprocess.DEVNULL,
                        stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
            started.append((port, process))
    deadline = time.monotonic() + wait * (2 if len(started) > 1 else 1)
    while time.monotonic() < deadline:
        if all(_healthy_port(port) for port, _process in started):
            for port, process in started:
                if port == OUT_PORT:
                    _priority(process, getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
            return
        for _port_number, process in started:
            if process.poll() is not None:
                raise LocalAIError(f"llama.cpp stopped (code {process.returncode})")
        time.sleep(0.5)
    raise LocalAIError("llama.cpp does not answer")


def _stop_locked() -> None:
    global _parked
    _parked = False
    for port, process in list(_processes.items()):
        _end(process)
        _processes.pop(port, None)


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
    """Removes the chosen model or models. llama.cpp goes too once no other model is left."""
    stop()
    root = root or base_dir()
    paths = [model_path(root)] + ([model_path(root, True)] if OUT_KEY else [])
    for path in [p for model in paths for p in (model, model + ".part")]:
        try:
            os.remove(path)
        except OSError:
            pass
    try:
        left = [n for n in os.listdir(root) if n.endswith((".gguf", ".part"))]
    except OSError:
        left = []
    if not left:
        shutil.rmtree(root, ignore_errors=True)
