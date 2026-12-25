"""Fork: how far the addon's built-in dictionary gets on its own, without the Windows program.

Loads the addon's own Lua files and translates the example lines (tests/quality). "right" lines are shown
as a sentence and mean the right thing, "words" show the meaning of the known words, "wrong" are shown as a
sentence and miss the meaning (the worst case), "nothing" keep only their link. Needs lupa.
python tools/measure_dictionary.py [show] prints every line that is not right (never those of TEST).
"""
import collections
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests", "quality"))

import cases  # noqa: E402
import dictionary_cases  # noqa: E402
from lupa import lua51  # noqa: E402


def load():
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute("PolyglotChatTranslator = {}")
    for name in ("OfflineData.lua", "OfflineMore.lua", "OfflineFree.lua", "Offline.lua"):
        with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", name), encoding="utf-8") as f:
            lua.execute(f.read())
    return lua.eval("PolyglotChatTranslator.Offline")


def judge(offline, case):
    kind, source, target, text, must, must_not = case
    if must == cases.SAME:
        return None
    if kind == "in":
        result, _, _, _, glosses, loose, *_ = (*offline.Incoming(text, target), None, None, None)[:7]
    else:
        result, coverage, glosses, _, loose, *_ = (*offline.Translate(text, source, target), None, None)[:6]
        if result and coverage < 0.8:                    # the addon sends such a message as typed
            result = None
    if result and offline.Whole(loose):
        ok = all(re.search(p, result, re.I) for p in must) and not any(re.search(p, result, re.I) for p in must_not)
        return ("right" if ok else "wrong"), result
    pairs = [f"{p[1]} = {p[2]}" for p in glosses.values()] if glosses else []
    return ("words" if len(pairs) >= 2 else "nothing"), ", ".join(pairs)


def main():
    offline = load()
    show = "show" in sys.argv[1:]
    langs = set(offline.LANGS.values())
    for name, lines in (("DEV", dictionary_cases.DEV), ("CHAT", cases.DEV + cases.MORE), ("TEST", dictionary_cases.TEST),
                        ("CHAT-TEST", cases.TEST)):
        count = collections.Counter()
        for case in lines:
            if case[0] not in ("in", "out") or not {case[1], case[2]} <= langs:
                continue
            outcome = judge(offline, case)
            if not outcome:
                continue
            count[outcome[0]] += 1
            if show and "TEST" not in name and outcome[0] != "right":
                print(f"{outcome[0]:8}{name} {case[1]}>{case[2]} {case[3]}\n         {outcome[1]}")
        total = sum(count.values())
        print(f"RESULT {name}: " + ", ".join(f"{k} {count[k]}" for k in ("right", "words", "wrong", "nothing")) + f" of {total}")


if __name__ == "__main__":
    main()
