"""Fork: measures how many typical chat lines (tests/quality/cases.py) a local model gets right.

Runs exactly the way the program does it, in local-only mode, on the processor (GitHub workflow "Lokale KI
prüfen", input quality). MODELS: comma-separated keys of localai.MODELS. SHOW_TEST=true prints the answers
of the held-back lines as well; leave it off while the instructions are being changed.
"""
import collections
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "tests", "quality"))

import cases  # noqa: E402
import localai  # noqa: E402
import translator  # noqa: E402


def problems(case, answer: str) -> list[str]:
    """What is wrong with the answer; an empty list if nothing is."""
    kind, _source, _target, text, must, must_not = case
    if must == cases.SAME:
        return [] if answer.strip() == text else ["changed"]
    found = ["missing " + p for p in must if not re.search(p, answer, re.IGNORECASE)]
    found += ["wrong " + p for p in must_not if re.search(p, answer, re.IGNORECASE)]
    if kind != "fix" and translator.unchanged(text, answer):
        found.append("unchanged")
    if len(answer) > (255 if kind == "rp" else 3 * len(text) + 40):
        found.append("too long")
    return found


def ask(t, case) -> tuple[str, str]:
    kind, _source, target, text = case[:4]
    if kind == "in":
        return t.translate_detect(text, target)
    if kind == "fix":
        return t.correct(text, target), ""
    if kind == "rp":
        return t.roleplay(text, target), ""
    return t.translate(text, target, outgoing=True), ""


def measure(key: str, show_test: bool) -> None:
    t = translator.Translator({"provider": "openai", "service": "builtin", "offline": True,
                               "openai": localai.settings(), "style": "everyday"})
    counts = collections.Counter()
    seconds = []
    for part, lines in (("DEV", cases.DEV), ("MORE", cases.MORE), ("TEST", cases.TEST)):
        for case in lines:
            kind, source, target, text = case[:4]
            began = time.monotonic()
            try:
                answer, detected = ask(t, case)
            except translator.TranslationError as exc:
                answer, detected = f"<{exc}>", ""
            seconds.append(time.monotonic() - began)
            wrong = problems(case, answer)
            if kind == "in":
                counts[part, "language"] += translator.same_language(detected, source)
                counts[part, "language", "of"] += 1
            counts[part, kind] += not wrong
            counts[part, kind, "of"] += 1
            counts[part, "all"] += not wrong
            counts[part, "all", "of"] += 1
            if part != "TEST" or show_test:
                print(f"{'ok  ' if not wrong else 'FAIL'} {part} {kind} {source}[{detected}]>{target} {text}\n"
                      f"       {answer}" + (f"\n       {'; '.join(wrong)}" if wrong else ""), flush=True)
    title = localai.MODELS[key]["title"]
    for part in ("DEV", "MORE", "TEST"):
        print(f"RESULT {title} {part}: " + ", ".join(
            f"{kind} {counts[part, kind]}/{counts[part, kind, 'of']}"
            for kind in ("all", "in", "out", "fix", "rp", "language") if counts[part, kind, "of"]), flush=True)
    print(f"RESULT {title} median {sorted(seconds)[len(seconds) // 2]:.1f} s per line", flush=True)


def main() -> int:
    translator.LOCAL_TIMEOUT = 300                      # the wording is measured, not this machine's speed
    localai.CPU_LEVEL = "high"                           # nothing else runs on this machine
    keys = [k.strip() for k in (os.environ.get("MODELS") or "g4-e4b").split(",") if k.strip() in localai.MODELS]
    for key in keys:
        localai.select(key)
        localai.install()
        localai.start(wait=900)
        try:
            measure(key, os.environ.get("SHOW_TEST") == "true")
        finally:
            localai.stop()
            localai.remove()
    return 0 if keys else 1


if __name__ == "__main__":
    sys.exit(main())
