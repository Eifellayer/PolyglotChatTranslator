"""Fork: what this computer has for a local AI (graphics card, memory, processor, disk), and which model fits.

Everything is read on this computer and shown only here. It works before anything is downloaded: the card
comes from Windows (DXGI), not from llama.cpp. The result is an estimate; the speed test measures it.
"""
from __future__ import annotations

import ctypes
import logging
import os
import shutil
import uuid

import localai

log = logging.getLogger(__name__)

GAME_GPU_GB = 2.0                                    # graphics memory the game and Windows keep for themselves
GAME_RAM_GB = 6.0                                    # the same for normal memory
WORK_GB = 0.7                                        # a model needs this beside its file: context and buffers
# Suggested are only models whose translations were compared (tests/quality), the better one first.
SUGGESTED = ("g4-12b", "g4-e4b")


class _Desc(ctypes.Structure):
    _fields_ = [("name", ctypes.c_wchar * 128), ("vendor", ctypes.c_uint), ("device", ctypes.c_uint),
                ("subsystem", ctypes.c_uint), ("revision", ctypes.c_uint), ("memory", ctypes.c_size_t),
                ("system_memory", ctypes.c_size_t), ("shared_memory", ctypes.c_size_t),
                ("luid_low", ctypes.c_uint), ("luid_high", ctypes.c_int), ("flags", ctypes.c_uint)]


def _method(pointer, index: int, *types):
    """The COM method at this place of the object's table."""
    table = ctypes.cast(pointer, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *types)(table[index])


def cards() -> list[tuple[str, float]]:
    """(name, GB of its own memory) of every graphics card; [] where it cannot be read."""
    found: list[tuple[str, float]] = []
    try:
        factory = ctypes.c_void_p()
        wanted = (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le)
        create = ctypes.WinDLL("dxgi").CreateDXGIFactory1
        create.restype = ctypes.c_long
        create.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
        if create(ctypes.byref(wanted), ctypes.byref(factory)) != 0 or not factory:
            return []
        try:
            for number in range(16):
                card = ctypes.c_void_p()
                # IDXGIFactory1::EnumAdapters1; it answers with an error after the last card
                if _method(factory, 12, ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p))(
                        factory, number, ctypes.byref(card)) != 0:
                    break
                try:
                    desc = _Desc()
                    if _method(card, 10, ctypes.POINTER(_Desc))(card, ctypes.byref(desc)) == 0 and not (
                            desc.flags & 2 or "Basic Render" in desc.name):          # drawn in software, no card
                        found.append((desc.name.strip(), desc.memory / 2 ** 30))
                finally:
                    _method(card, 2)(card)               # Release
        finally:
            _method(factory, 2)(factory)
    except Exception as exc:  # noqa: BLE001 - not Windows, or the call is not there: the check goes on without
        log.warning("graphics cards cannot be read: %s", exc)
    return found


def look() -> dict:
    """card, gpu_gb, ram_gb, threads, disk_gb; a value that cannot be read is "" or None."""
    found = cards()
    best = max(found, key=lambda c: (bool(localai.DEDICATED.search(c[0])), c[1]), default=("", None))
    memory = localai.memory_gb()
    folder = localai.base_dir()
    while not os.path.isdir(folder) and os.path.dirname(folder) != folder:
        folder = os.path.dirname(folder)
    try:
        disk = shutil.disk_usage(folder).free / 1000 ** 3
    except OSError:
        disk = None
    pc = {"card": best[0], "gpu_gb": best[1], "ram_gb": memory[1] if memory else None,
          "threads": os.cpu_count() or 4, "disk_gb": disk}
    log.warning("setup: this PC: %s", pc)
    return pc


def verdict(key: str, pc: dict) -> str:
    """fast: fits on the graphics card beside the game. fine: quick enough, partly or fully on the
    processor. slow: runs, but chat lines take long. big: not enough memory."""
    model = localai.MODELS[key]
    need = model["download_mb"] / 1074 + WORK_GB
    card = max(0.0, (pc.get("gpu_gb") or 0) - GAME_GPU_GB)
    memory = pc.get("ram_gb") or 16.0
    if card >= need:
        return "fast" if memory >= 7.5 else "big"
    if memory < model["ram_gb"] + GAME_RAM_GB:
        return "big"
    small = model["download_mb"] <= localai.MODELS["g4-e4b"]["download_mb"]
    return "fine" if small and (card >= need / 2 or pc.get("threads", 4) >= 8) else "slow"


def suggest(pc: dict) -> str:
    """The model to suggest, "" when an online service is the better choice for this computer."""
    for wanted in (("fast",), ("fast", "fine")):
        for key in SUGGESTED:
            if verdict(key, pc) in wanted:
                return key
    return ""


def room(key: str, pc: dict) -> bool:
    """Is there space on the disk for the download (and a little to spare)?"""
    return pc.get("disk_gb") is None or pc["disk_gb"] >= localai.MODELS[key]["download_mb"] / 1000 + 2


def smaller(key: str) -> str:
    """The next smaller model of the same family, "" when there is none."""
    size = localai.MODELS[key]["download_mb"]
    found = [k for k, m in localai.MODELS.items() if k.startswith("g4-") and m["download_mb"] < size]
    return max(found, key=lambda k: localai.MODELS[k]["download_mb"], default="")
