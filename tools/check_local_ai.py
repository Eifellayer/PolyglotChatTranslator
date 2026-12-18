"""Fork: end-to-end check of the built-in local AI on Windows (GitHub workflow "Lokale KI prüfen").

Downloads llama.cpp and the model exactly as the program does, starts the server CPU-only, translates a few
chat lines in local-only mode (nothing else may go to the internet) and prints results, timings and memory.
Run: python tools/check_local_ai.py
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))

import localai  # noqa: E402
import translator  # noqa: E402

LINES = [
    ("de", "hey, does anyone know where the quest giver for the dragon is?"),
    ("de", "привет всем, кто идёт в подземелье?"),
    ("de", "jeg skal lige hente mine ting, 2 min"),
    ("de", "LFM tank for SM cath, pst"),
    ("de", "ich bin gleich wieder da"),
    ("de", "kann mir jemand beim boss helfen? ich schaff den nicht allein"),
    ("de", "мне нужен танк и хил, пишите в лс"),
    ("de", "har nogen lyst til at tage en dungeon med mig?"),
    ("en", "können wir gleich weitermachen? ich brauch noch kurz"),
    ("da", "wir warten noch auf den heiler"),
    ("ru", "danke für die gruppe, bis morgen"),
]


def memory_mb() -> str:
    name = localai.SERVER_EXE[:-4]
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          f"Get-Process {name} | ForEach-Object {{ 'private ' + [int]($_.PrivateMemorySize64/1MB) + "
                          f"' MB, working set ' + [int]($_.WorkingSet64/1MB) + ' MB' }}"],
                         capture_output=True, text=True).stdout.strip()
    return out or "?"


def check_pair(pair: str) -> int:
    """PAIR=<incoming>,<own messages>: two models side by side, each on its own port."""
    incoming, outgoing = [k.strip() for k in pair.split(",")][:2]
    localai.select(incoming, 0, outgoing)
    assert localai.OUT_KEY == outgoing, "unknown model key"
    started = time.monotonic()
    localai.install(lambda step, done, total: None)
    print(f"setup: {time.monotonic() - started:.0f} s, installed={localai.installed_all()}", flush=True)
    started = time.monotonic()
    try:
        localai.start(wait=600)
    except localai.LocalAIError:
        for out in (False, True):
            with open(localai.log_path(None, out), encoding="utf-8", errors="replace") as f:
                print(f.read()[-2000:])
        raise
    print(f"start: {time.monotonic() - started:.0f} s; serving {localai.running_model()} and "
          f"{localai.running_model(out=True)}", flush=True)
    config = {"provider": "openai", "offline": True, "openai": localai.settings(), "openai_out": localai.settings(True)}
    t = translator.Translator(config)
    for label, work in (("incoming", lambda: t.translate_detect("привет всем, кто идёт в подземелье?", "de")),
                        ("outgoing", lambda: t.translate("wir warten noch auf den heiler", "en", outgoing=True)),
                        ("spelling", lambda: t.correct("hat jemant lust auf die instanz heute abend?", "de"))):
        began = time.monotonic()
        print(f"{label:9} {time.monotonic() - began:5.1f} s  {work()}" if False else
              (lambda result: f"{label:9} {time.monotonic() - began:5.1f} s  {result}")(work()), flush=True)
    print("memory:", memory_mb().replace("\n", " | "), flush=True)
    localai.stop()
    time.sleep(2)
    print("after stop:", localai.healthy(), localai.healthy(out=True))
    return 0


def main() -> int:
    if os.environ.get("PAIR"):
        return check_pair(os.environ["PAIR"])
    last = {}

    def progress(step, done, total):
        pct = int(done * 100 / total) if total else 0
        if pct // 10 != last.get(step, -1):
            last[step] = pct // 10
            print(f"  {step}: {pct} % of {total // 1_000_000} MB", flush=True)

    started = time.monotonic()
    localai.install(progress)
    print(f"setup: {time.monotonic() - started:.0f} s, installed={localai.installed()}", flush=True)
    started = time.monotonic()
    try:
        localai.start(wait=600)
    except localai.LocalAIError:
        with open(localai.log_path(), encoding="utf-8", errors="replace") as f:
            print(f.read()[-3000:])
        raise
    print(f"start: {time.monotonic() - started:.0f} s, threads={localai.threads()}", flush=True)
    print("memory:", memory_mb(), flush=True)

    def no_internet(*_args, **_kwargs):
        raise AssertionError("local-only mode asked Google")
    translator.google = translator.google_detect = no_internet
    t = translator.Translator({"provider": "openai", "service": "builtin", "offline": True,
                               "openai": localai.settings(), "style": "everyday"})
    assert t.offline()
    failures = 0
    for target, text in LINES:
        started = time.monotonic()
        try:
            result, source = t.translate_detect(text, target)
            print(f"[{source or '?'} > {target}] {time.monotonic() - started:4.1f} s  {text}\n    -> {result}", flush=True)
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"[FAIL > {target}] {text}: {exc}", flush=True)
    for text in ("ich bin glech wieder da, muss nur kurtz was essen", "hat jemant lust auf die instanz heute abend?",
                 "LFM tank für SM, bitte /w", "danke für die grupe leute war echt lustig",
                 "can sombody help me with this quets pls", "im comming in 5 min, waite for me"):
        started = time.monotonic()
        fixed = t.correct(text, "de")
        print(f"fix {time.monotonic() - started:4.1f} s  {text}\n    -> {fixed}", flush=True)
    for text in ("bin gleich zurück, muss kurz afk", "hat wer lust mit in die höhle zu kommen?",
                 "danke fürs mitnehmen, war ne coole runde", "wo gibts hier was zu trinken"):
        started = time.monotonic()
        spoken = t.roleplay(text, "de")
        print(f"rp  {time.monotonic() - started:4.1f} s  {text}\n    -> {spoken}", flush=True)
    started = time.monotonic()
    print("everyday:", t.translate_either("Wo finde ich den Lehrer?", "de", "en"),
          f"({time.monotonic() - started:.1f} s)")
    print("memory:", memory_mb(), flush=True)
    localai.stop()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
