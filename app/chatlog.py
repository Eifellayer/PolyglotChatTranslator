"""Fork: the conversation in the main window, drawn as pairs of speech bubbles.

App._write() hands over the same (text, tag) lines as ever. A list that starts with a "meta" line is a
message: channel and author, the original, the translation, then its state. Everything else is a line of text.
Tags: meta, original, incoming (translated for the player), outgoing (written by the player), own (rewritten in
the player's own language), typed (direction unknown), note, error, link and whatever on_click() registers.
"""
from __future__ import annotations

import re
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

import theme

KEEP = 120                                           # messages and lines kept
# Which bubble the original and the translation get: gold is the player's own language, blue any other.
SIDES = {"incoming": ("foreign", "mine"), "outgoing": ("mine", "foreign"), "own": ("mine", "mine"),
         "typed": ("plain", "plain")}
# The game's chat colors, by words in the label the addon sends (German, English, Turkish) or the prefix.
CHANNEL_COLORS = (
    ("#ff80ff", ("flüster", "whisper", "fısıltı", "/w", "/cw")), ("#ff9040", ("schlachtzug", "raid", "instan")),
    ("#aaaaff", ("gruppe", "party", "grup", "/p")), ("#40e040", ("gilde", "guild", "offizier", "officer", "lonca", "/g")),
    ("#ff5050", ("schreien", "yell", "bağır", "/y")), ("", ("sagen", "say", "söyle", "/s", "manuell", "typed", "elle")),
)
SEARCH_CHANNELS = ("gruppensuche", "lookingfor", "lfg")
META = re.compile(r"^\[(.+?)\]\s*(.*)$", re.S)


def channel_color(label: str) -> str:
    """The game's color of a chat channel; "" for the normal text color."""
    label = label.lower()
    if not any(word in label for word in SEARCH_CHANNELS):
        for color, words in CHANNEL_COLORS:
            if any(word in label for word in words):
                return color
    return "#ffc0c0"


class ChatLog(tk.Frame):
    def __init__(self, parent, size: int):
        super().__init__(parent, bd=0)
        self.font = tkfont.Font(root=self, family=theme.BODY_FONT, size=size)
        self.small = tkfont.Font(root=self, family=theme.BODY_FONT, size=max(size - 2, 8))
        self.under = tkfont.Font(root=self, family=theme.BODY_FONT, size=max(size - 2, 8), underline=True)
        self.canvas = tk.Canvas(self, bd=0, highlightthickness=0, width=10, height=10)
        self.bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview, style="TF.Vertical.TScrollbar")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=self._scrolled)
        self.entries: list = []                      # [parts, canvas tag, pictures, height]
        self.actions: dict = {}                      # tag -> function
        self._count, self._end, self._width, self._waiting = 0, theme.px(12), 0, None
        self.canvas.bind("<Configure>", self._resized)
        self.canvas.bind("<MouseWheel>", lambda e: self._wheel(-1 if e.delta > 0 else 1))
        self.canvas.bind("<Button-4>", lambda _e: self._wheel(-1))
        self.canvas.bind("<Button-5>", lambda _e: self._wheel(1))
        theme.paint(self, self._repaint)

    # ---- used by the program ---------------------------------------------------------
    def write(self, parts) -> None:
        follow = self.canvas.yview()[1] > 0.999      # someone who scrolled up to read stays there
        self._add([(text, tag) for text, tag in parts])
        self._trim()
        self._region()
        if follow:
            self.canvas.yview_moveto(1.0)

    def clear(self) -> None:
        self.canvas.delete("all")
        self.entries.clear()
        self._end = theme.px(12)
        self._region()

    def to_end(self) -> None:
        self.canvas.yview_moveto(1.0)

    def on_click(self, tag: str, action) -> None:
        self.actions[tag] = action

    def tags_at(self, x: int, y: int) -> set:
        """The tags (App._fixable_tags) of the message at this place of the window."""
        y = self.canvas.canvasy(y)
        for item in self.canvas.find_overlapping(x, y, x, y):
            for name in self.canvas.gettags(item):
                for entry in self.entries:
                    if entry[1] == name:
                        return {t for _text, tag in entry[0] if isinstance(tag, tuple) for t in tag}
        return set()

    # ---- drawing ---------------------------------------------------------------------
    def _wheel(self, direction: int) -> str:
        if self.canvas.yview() != (0.0, 1.0):
            self.canvas.yview_scroll(direction * 3, "units")
        return "break"

    def _scrolled(self, first, last) -> None:
        self.bar.set(first, last)

    def _region(self) -> None:
        height = self.canvas.winfo_height()
        self.canvas.configure(scrollregion=(0, 0, self._width or 1, max(self._end, height)),
                              yscrollincrement=theme.px(12))
        needed = self._end > height > 1
        if needed != bool(self.bar.place_info()):    # over the edge: showing it must not wrap the text anew
            if needed:
                self.bar.place(relx=1.0, y=2, relheight=1.0, height=-4, anchor="ne")
            else:
                self.bar.place_forget()

    def _resized(self, event) -> None:
        if event.width == self._width:
            self._region()
            self.canvas.yview_moveto(1.0)
            return
        first, self._width = not self._width, event.width
        if first:
            self._redraw()
            return
        if self._waiting:
            self.after_cancel(self._waiting)
        self._waiting = self.after(80, self._redraw)     # once the edge is no longer being dragged

    def _repaint(self) -> None:
        self.configure(bg=theme.color("win"))
        self.canvas.configure(bg=theme.color("win"))
        self._redraw()

    def _redraw(self) -> None:
        self._waiting = None
        parts = [entry[0] for entry in self.entries]
        self.clear()
        for lines in parts:
            self._add(lines)
        self._region()
        self.canvas.yview_moveto(1.0)

    def _trim(self) -> None:
        extra = self.entries[:-KEEP] if len(self.entries) > KEEP else []
        if not extra:
            return
        for entry in extra:
            self.canvas.delete(entry[1])
        del self.entries[:len(extra)]
        gone = sum(entry[3] for entry in extra)
        self.canvas.move("all", 0, -gone)
        self._end -= gone

    def _add(self, parts) -> None:
        if not parts:
            return
        self._count += 1
        entry = [parts, f"entry{self._count}", [], 0]
        self.entries.append(entry)
        top = self._end
        if self._tag_of(parts[0][1]) == "meta" and len(parts) > 1:
            bottom = self._message(entry, top)
        else:
            bottom = top
            for text, tag in parts:
                bottom = self._line(entry, bottom, text, self._tag_of(tag)) + theme.px(3)
            bottom += theme.px(6)
        entry[3] = bottom - top
        self._end = bottom

    @staticmethod
    def _tag_of(tag) -> str:
        return tag[0] if isinstance(tag, tuple) else tag

    def _room(self) -> int:
        return max(theme.px(200), (self._width or theme.px(480)) - 2 * theme.px(18))

    def _text(self, entry, x: int, y: int, text: str, ink: str, font, width: int = 0, tags=()) -> int:
        return self.canvas.create_text(x, y, text=text, fill=ink, font=font, anchor="nw", width=width,
                                       tags=(entry[1], *tags))

    def _line(self, entry, y: int, text: str, tag: str) -> int:
        """One line outside a message; returns its lower edge."""
        action = self.actions.get(tag)
        ink = theme.color("gold" if action else "bad" if tag == "error" else "dim")
        item = self._text(entry, theme.px(18), y, text, ink, self.under if action else self.small, self._room())
        if action:
            self.canvas.tag_bind(item, "<Button-1>", lambda _e: action())
            self.canvas.tag_bind(item, "<Enter>", lambda _e: self.canvas.configure(cursor="hand2"))
            self.canvas.tag_bind(item, "<Leave>", lambda _e: self.canvas.configure(cursor=""))
        return self.canvas.bbox(item)[3]

    def _bubble(self, entry, x: int, y: int, text: str, kind: str, most: int) -> tuple:
        """Draws a bubble with its upper left corner at x, y; returns its right and lower edge."""
        side, above = theme.px(13), theme.px(6)
        item = self._text(entry, x + side, y + above, text, theme.bubble_ink(kind), self.font)
        left, top, right, bottom = self.canvas.bbox(item)
        if right - left > most - 2 * side:
            self.canvas.itemconfigure(item, width=most - 2 * side)
            left, top, right, bottom = self.canvas.bbox(item)
        width, height = right - left + 2 * side, bottom - top + 2 * above
        photo = theme.bubble(self.canvas, width, height, kind)
        entry[2].append(photo)
        ring = theme.px(2)
        self.canvas.create_image(x - ring, y - ring, image=photo, anchor="nw", tags=(entry[1],))
        self.canvas.tag_raise(item)
        return x + width, y + height

    def _width_of(self, text: str) -> int:
        return max(self.font.measure(line) for line in text.split("\n")) + 2 * theme.px(13)

    def _message(self, entry, y: int) -> int:
        parts, x, room = entry[0], theme.px(18), self._room()
        found = META.match(parts[0][0])
        label, author = found.groups() if found else ("", parts[0][0])
        at = x
        if label:
            item = self._text(entry, at, y, label, channel_color(label) or theme.color("text"), self.small)
            at = self.canvas.bbox(item)[2] + theme.px(8)
        item = self._text(entry, at, y, " ".join(author.split()), theme.color("dim"), self.small)
        beside, line = self.canvas.bbox(item)[2] + theme.px(10), y
        y += self.small.metrics("linespace") + theme.px(4)

        original = parts[1][0]
        result = next(((text, self._tag_of(tag)) for text, tag in parts[2:] if self._tag_of(tag) in SIDES), None)
        rest = [(text, self._tag_of(tag)) for text, tag in parts[2:] if self._tag_of(tag) not in SIDES]
        kind = result[1] if result else parts[1][1][1] if isinstance(parts[1][1], tuple) else "typed"
        sides = SIDES[kind]
        right, bottom = self._bubble(entry, x, y, original, sides[0], round(room * 0.9))
        if result:
            overlap, step = theme.px(8), theme.px(16)
            if right - overlap + self._width_of(result[0]) <= x + room:
                right, bottom = self._bubble(entry, right - overlap, y + step, result[0], sides[1], room)
            else:                                    # not enough room beside it: below, overlapping a little
                right, bottom = self._bubble(entry, x + theme.px(24), bottom - theme.px(5), result[0], sides[1],
                                             room - theme.px(24))
        for index, (text, tag) in enumerate(rest):
            ink = theme.color("bad" if tag == "error" else "good" if text.startswith("✔") else "dim")
            wide = self.small.measure(text)
            if not index and right + theme.px(10) + wide <= x + room:
                self._text(entry, right + theme.px(10), bottom - self.small.metrics("linespace") - theme.px(2),
                           text, ink, self.small)
                continue
            if not index and beside + wide <= x + room:
                self._text(entry, beside, line, text, ink, self.small)
                continue
            item = self._text(entry, x, bottom + theme.px(5), text, ink, self.small, room)
            bottom = self.canvas.bbox(item)[3]
        return bottom + theme.px(14)
