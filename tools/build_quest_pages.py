"""Writes the CurseForge pages of the six TranslateQuest Forever packs: docs/curseforge-quests/<language>.md.

    python tools/build_quest_pages.py            the six pages
    python tools/build_quest_pages.py --preview  and .release/quest-pages-preview.html with the pictures inside

One source for all: src/en.md is the English half of every page, src/<language>.md the half in the pack's language.
Numbers come from the packs themselves (quest_pack_facts.py). Each paragraph is one line, because CurseForge keeps
single line breaks.
"""
import base64
import html
import io
import os
import re
import sys

sys.dont_write_bytecode = True
from quest_pack_facts import PACKS, ROOT, counts, number, percent, total

DOCS = os.path.join(ROOT, "docs", "curseforge-quests")
PICS = "https://raw.githubusercontent.com/aktalaybilisim/TranslateForever/main/media/gallery/quests/%s"
ROSETTA = "**[Forever Rosetta Stone](https://github.com/rphlmr/forever-rosetta-stone)**"
KRIGSKRAFT = "**[Världen av Krigskraft](https://www.curseforge.com/wow/addons/varlden-av-krigskraft)**"
OPEN_FONTS = "the text is written in two open-licensed fonts that have %s, because the game's quest font lacks some of them."
DRAWN = "The quest windows in the pictures are drawn illustrations with the pack's own texts."
AI = "The %s texts are AI translations by " + ROSETTA + " (Raphaël / rphlmr), shared under the MIT license."

# The language's name in English and in itself, the two letters for its letters and sources, in English and its own words.
LANGS = {
    "tr": dict(
        lang="Turkish", native="Türkçe", letters="the game's quest font has no ş, ğ, ı or İ, so they are shown as s, g, i and I. ç, ö and ü are written as they are.",
        sources=AI % "Turkish" + " In 1,122 quests, PlusWorks Studio translated the missing texts from the English, also with AI.",
        own_sources="Türkçe metinler " + ROSETTA + " (Raphaël / rphlmr) projesinin MIT lisansıyla paylaştığı yapay zekâ çevirileridir. 1.122 görevde eksik kalan metinleri ise PlusWorks Studio, yine yapay zekâ yardımıyla İngilizce aslından çevirdi.",
        pictures=DRAWN + " The two quest pages under \"The same quest, in Turkish\" are real screenshots."),
    "da": dict(
        lang="Danish", native="Dansk", letters="the game's own quest font has æ, ø and å, so the text looks like the rest of the game.",
        sources=AI % "Danish",
        own_sources="De danske tekster er AI-oversættelser fra " + ROSETTA + " (Raphaël / rphlmr), delt under MIT-licensen."),
    "sv": dict(
        lang="Swedish", native="Svenska", letters="the game's own quest font has å, ä and ö, so the text looks like the rest of the game.",
        sources=("Most of t" + AI[1:]) % "Swedish" + " About one text in six comes from " + KRIGSKRAFT + " (Ninsew), also under the MIT license.",
        own_sources="De flesta av de svenska texterna är AI-översättningar från " + ROSETTA + " (Raphaël / rphlmr), delade under MIT-licensen. Ungefär var sjätte text kommer från " + KRIGSKRAFT + " (Ninsew), också under MIT-licensen."),
    "hr": dict(
        lang="Croatian", native="Hrvatski", letters=OPEN_FONTS % "č, ć, đ, š and ž",
        sources=AI % "Croatian",
        own_sources="Hrvatski tekstovi su AI-prijevodi iz projekta " + ROSETTA + " (Raphaël / rphlmr), objavljeni pod licencom MIT."),
    "pl": dict(
        lang="Polish", native="Polski", letters=OPEN_FONTS % "ą, ć, ę, ł, ń, ś, ź and ż",
        missing="About one title in ten is missing too; those titles stay in English. ",
        sources=AI % "Polish",
        own_sources="Polskie teksty to tłumaczenia AI z projektu " + ROSETTA + " (Raphaël / rphlmr), udostępnione na licencji MIT."),
    "ro": dict(
        lang="Romanian", native="Română", letters="the text is written in two open-licensed fonts that have ă, ș and ț, because the game's quest font does not have them.",
        sources=AI % "Romanian",
        own_sources="Textele în română sunt traduceri AI din proiectul " + ROSETTA + " (Raphaël / rphlmr), distribuite sub licența MIT."),
}


def read(name):
    with io.open(os.path.join(DOCS, "src", name + ".md"), encoding="utf-8") as f:
        return f.read().strip("\n")


def fill(text, code, numbers, more):
    have = counts(code)
    values = dict(
        {k: number(have[r], numbers) for k, r in (("N", "quests"), ("TITLES", "title"), ("STORIES", "description"),
                                                 ("OBJECTIVES", "objective"), ("PROGRESS", "progress"), ("TURNIN", "reward"))},
        ALL=number(total(), numbers), P=percent(have["quests"], numbers), XX=code.upper(), PICS=PICS % code, **more)
    text = re.sub(r"\{([A-Z]+)\}", lambda m: values[m.group(1)], text)
    return text


def build(code):
    d = LANGS[code]
    english = fill(read("en"), code, "en", dict(LANG=d["lang"], LETTERS=d["letters"], MISSING=d.get("missing", ""),
                                                SOURCES=d["sources"], PICTURES=d.get("pictures", DRAWN)))
    own = fill(read(code), code, code, dict(SOURCES=d["own_sources"]))
    page = "%s\n\n---\n\n## %s\n\n%s\n" % (english, d["native"], own)
    with io.open(os.path.join(DOCS, code + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    return page


# ---- the preview: only what these pages use ----------------------------------------------------------------------
CSS = """body{background:#1b1b1f;color:#dcdce0;font:16px/1.6 Segoe UI,sans-serif;margin:0}
main{max-width:820px;margin:0 auto;padding:20px}nav{position:sticky;top:0;background:#111115;padding:12px 20px;display:flex;gap:18px;flex-wrap:wrap}
nav a{font-weight:600}img{width:100%;border-radius:6px}h1{color:#ffd24a;border-top:4px solid #ffd24a;padding-top:24px;margin-top:80px;scroll-margin-top:40px}
h2{color:#fff;font-size:26px;margin:40px 0 12px}h3{color:#fff;margin:28px 0 8px}b{color:#fff}a{color:#f48a4a}
code{background:#2c2c33;padding:1px 6px;border-radius:4px}table{border-collapse:collapse;width:100%}
td,th{border:1px solid #3a3a42;padding:6px 10px;text-align:left}hr{border:0;border-top:1px solid #3a3a42;margin:48px 0}.sum{color:#a9a9b2}"""


def picture(m):
    with open(os.path.join(ROOT, *m.group(2).split("/main/")[-1].split("/")), "rb") as f:
        return '<img alt="%s" src="data:image/jpeg;base64,%s">' % (m.group(1), base64.b64encode(f.read()).decode())


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"!\[([^\]]*)\]\(([^)]*)\)", picture, t)
    t = re.sub(r"`([^`]*)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", r'<a href="\2">\1</a>', t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def block(b):
    lines = b.split("\n")
    if b == "---":
        return "<hr>"
    if b.startswith("#"):
        n = len(b.split()[0])
        return "<h%d>%s</h%d>" % (n, inline(b[n + 1:]), n)
    if b.startswith("|"):
        row = lambda l, tag: "<tr>%s</tr>" % "".join("<%s>%s</%s>" % (tag, inline(c.strip()), tag) for c in l.strip("|").split("|"))
        return "<table>%s%s</table>" % (row(lines[0], "th"), "".join(row(l, "td") for l in lines[2:]))
    if re.match(r"- |\d+\. ", b):
        tag = "ul" if b[0] == "-" else "ol"
        return "<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % inline(re.sub(r"^(- |\d+\. )", "", l)) for l in lines), tag)
    return "<p>%s</p>" % inline(b)


def summaries():
    """The one-line summaries: the table in docs/curseforge-quests.md."""
    with io.open(os.path.join(ROOT, "docs", "curseforge-quests.md"), encoding="utf-8") as f:
        return dict(re.findall(r"^\| TranslateQuest Forever ([A-Z]{2}) \| \d+ \|.*\| ([^|]+) \|$", f.read(), re.M))


if __name__ == "__main__":
    pages = {c: build(c) for c in PACKS}
    for c, p in pages.items():
        print("%s.md %d words" % (c, len(p.split())))
    if "--preview" in sys.argv:
        lines = summaries()
        out = os.path.join(ROOT, ".release", "quest-pages-preview.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with io.open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("<!doctype html><html><meta charset=utf-8><title>TranslateQuest Forever: six CurseForge pages</title><style>%s</style><nav>%s</nav><main>" % (
                CSS, "".join('<a href="#%s">%s</a>' % (c, LANGS[c]["native"]) for c in pages)))
            for c, p in pages.items():
                f.write('<h1 id=%s>TranslateQuest Forever %s</h1><p class=sum>%s</p>' % (c, c.upper(), html.escape(lines.get(c.upper(), ""))))
                f.write("".join(block(b.strip("\n")) for b in re.split(r"\n\s*\n", p) if b.strip()))
        print(out)
