"""What the six published quest packs hold, read from the packs themselves (addon/TranslateForever_Quests_*), and how each
language writes its numbers. Used by the store pages (build_quest_pages.py) and their cards (gallery/quest_cards.py)."""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKS = {"tr": "trTR", "da": "daDK", "sv": "svSE", "hr": "hrHR", "pl": "plPL", "ro": "roRO"}
ROLES = ("title", "objective", "description", "progress", "reward")


def total():
    with io.open(os.path.join(ROOT, "data", "quests", "manifest.json"), encoding="utf-8") as f:
        return json.load(f)["totalPlayableQuests"]


def quests(code):
    """Every quest of a pack: {number: {role: text}}, only the texts it has."""
    folder = os.path.join(ROOT, "addon", "TranslateForever_Quests_" + PACKS[code])
    out = {}
    for name in sorted(os.listdir(folder)):
        if not name.startswith("Data_"):
            continue
        with io.open(os.path.join(folder, name), encoding="utf-8", newline="") as f:
            for line in f.read().split("\n"):
                cells = line.split("\t")
                if len(cells) == 6 and cells[0].isdigit():
                    texts = [c.replace("\\n", "\n").replace("\\\\", "\\") for c in cells[1:]]
                    out[int(cells[0])] = {r: t for r, t in zip(ROLES, texts) if t}
    return out


def counts(code):
    """{"quests": n, "title": n, ...}"""
    pack = quests(code)
    return dict({r: sum(1 for q in pack.values() if r in q) for r in ROLES}, quests=len(pack))


def number(n, code):
    if code == "pl":
        return str(n) if n < 10000 else "{:,}".format(n).replace(",", " ")
    return "{:,}".format(n).replace(",", {"en": ",", "sv": " "}.get(code, "."))


def percent(n, code):
    value = "%.1f" % (100 * n / total())
    if code == "en":
        return value + "%"
    value = value.replace(".", ",")
    return {"tr": "%" + value, "pl": value + "%", "ro": value + "%"}.get(code, value + " %")


if __name__ == "__main__":
    for c in PACKS:
        print(c, counts(c), percent(counts(c)["quests"], c), number(counts(c)["quests"], c))
