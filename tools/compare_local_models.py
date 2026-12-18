"""Fork: compares local models on typical chat lines (GitHub workflow "Lokale KI prüfen", input compare;
input models: comma-separated keys of localai.MODELS). Each runs exactly as in the program, on the
processor; results, timings and memory are printed side by side. Each model is removed again after its run.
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


EXTRA = [("fix", "hat jemant lust auf die instanz heute abend?"), ("fix", "can sombody help me with this quets pls"),
         ("rp", "bin gleich zurück, muss kurz afk"), ("rp", "hat wer lust mit in die höhle zu kommen?"),
         # Own messages into languages with another script: nothing may be dropped (greeting plus noun).
         ("ja", "Hallo Bär"), ("ja", "Hallo, wie geht es dir?"), ("ja", "danke für die Gruppe, bis morgen"),
         ("zh-CN", "Hallo Bär"), ("ko", "Hallo Bär"), ("ru", "Hallo Bär"),
         ("en", "hat jemand [Donnerzorn, Gesegnete Klinge des Windsuchers] gesehen? Hansi sucht das"),
         ("pl", "wir warten noch auf den Heiler, dann gehen wir in die Höhle")]


def run_extra() -> list[str]:
    t = translator.Translator({"provider": "openai", "service": "builtin", "offline": True,
                               "openai": localai.settings(), "style": "everyday"})
    out = []
    for kind, text in EXTRA:
        started = time.monotonic()
        if kind == "fix":
            result = t.correct(text, "de")
        elif kind == "rp":
            result = t.roleplay(text, "de")
        else:
            result = t.translate(text, kind, outgoing=True)
        out.append(f"{time.monotonic() - started:4.1f} s {result}")
    return out


def main() -> int:
    keys = [k.strip() for k in (os.environ.get("MODELS") or "small,large").split(",") if k.strip() in localai.MODELS]
    results, extra = {}, {}
    for key in keys:
        localai.select(key)
        started = time.monotonic()
        try:
            localai.install()
            print(f"{key}: setup {time.monotonic() - started:.0f} s, file {os.path.getsize(localai.model_path()) / 1e9:.2f} GB, "
                  f"layers {localai.model_layers(localai.model_path())}", flush=True)
            started = time.monotonic()
            localai.start(wait=900)
            print(f"{key}: start {time.monotonic() - started:.0f} s", flush=True)
            results[key] = run_gemma()
            extra[key] = run_extra()
            print(f"{key}: memory", memory(), flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"{key}: FAILED {exc}", flush=True)
            try:
                with open(localai.log_path(), encoding="utf-8", errors="replace") as f:
                    print(f.read()[-3000:], flush=True)
            except OSError:
                pass
        localai.stop()
        localai.remove()
    for i, (src, text) in enumerate(LINES):
        print(f"\n[{src}] {text}")
        for key in results:
            print(f"  {localai.MODELS[key]['title']:12} {results[key][i]}")
    for i, (kind, text) in enumerate(EXTRA):
        print(f"\n[{kind}] {text}")
        for key in extra:
            print(f"  {localai.MODELS[key]['title']:12} {extra[key][i]}")
    return 0 if len(results) == len(keys) else 1


def memory() -> str:
    import subprocess
    name = localai.SERVER_EXE[:-4]
    return subprocess.run(["powershell", "-NoProfile", "-Command",
                           f"Get-Process {name} | ForEach-Object {{ 'private ' + [int]($_.PrivateMemorySize64/1MB) + ' MB' }}"],
                          capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    sys.exit(main())
