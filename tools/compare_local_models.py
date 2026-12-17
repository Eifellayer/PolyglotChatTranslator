"""Fork: compares the two local model sizes on typical chat lines (GitHub workflow "Lokale KI prüfen",
input compare). Both run exactly as in the program; results, timings and memory are printed side by side.
"""
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))

import localai  # noqa: E402
import translator  # noqa: E402

LINES = [
    ("en", "anyone up for a quick run? need 1 more dps, pst"),
    ("en", "brb gotta feed the dog lol"),
    ("en", "wait for me guys, almost there"),
    ("en", "u guys mind if i afk 5 min? kid woke up"),
    ("da", "skal vi tage en runde mere inden jeg går i seng"),
    ("da", "vent lige, jeg skal reparere mit gear"),
    ("sv", "vänta lite, jag måste laga mat"),
    ("sv", "kan nån tanka? jag kan heala"),
    ("ru", "ребят, подождите пару минут, я отойду"),
    ("ru", "кто идёт в подземелье? нужен хил"),
]
NAMES = translator.LANGUAGE_NAMES

def run_gemma() -> list[str]:
    t = translator.Translator({"provider": "openai", "service": "builtin", "offline": True,
                               "openai": localai.settings(), "style": "everyday"})
    out = []
    for _src, text in LINES:
        started = time.monotonic()
        result, source = t.translate_detect(text, "de")
        out.append(f"{time.monotonic() - started:4.1f} s [{source}] {result}")
    return out


def main() -> int:
    results = {}
    for key in ("small", "large"):
        localai.select(key)
        started = time.monotonic()
        localai.install()
        print(f"{key}: setup {time.monotonic() - started:.0f} s", flush=True)
        localai.start(wait=900)
        results[key] = run_gemma()
        print(f"{key}: memory", memory(), flush=True)
        localai.stop()
    for (src, text), a, b in zip(LINES, results["small"], results["large"]):
        print(f"\n[{src}] {text}\n  4B:  {a}\n  12B: {b}")
    return 0


def memory() -> str:
    import subprocess
    name = localai.SERVER_EXE[:-4]
    return subprocess.run(["powershell", "-NoProfile", "-Command",
                           f"Get-Process {name} | ForEach-Object {{ 'private ' + [int]($_.PrivateMemorySize64/1MB) + ' MB' }}"],
                          capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    sys.exit(main())
